from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, replace

from moonlight.protocol.agent_decision import (
    BlockedDecision,
    FinalDecision,
    ToolDecision,
    parse_agent_decision,
)
from moonlight.protocol.execution_plan import PlanStep, parse_execution_plan
from moonlight.protocol.model_request import ModelRequest, build_model_request
from moonlight.runtime.execution_budget import BudgetLimits, BudgetSnapshot, ExecutionBudget
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.long_term_memory import LongTermMemory
from moonlight.runtime.short_term_memory import ShortTermMemory
from moonlight.tools.tool_dispatcher import (
    ToolHandler,
    ToolSuccess,
    dispatch_tool_result,
    tool_failure,
)

_PLAN_INSTRUCTION = (
    'Planning phase. Return only a JSON object with a "steps" array. Each step has '
    '"step_id", "instruction" and "depends_on" (an array of prerequisite step IDs).'
)
_FINAL_INSTRUCTION = (
    'Final phase. Use the verified progress and return {"kind":"final","answer":"..."} '
    'or {"kind":"blocked","reason":"..."} as JSON.'
)


@dataclass(frozen=True, kw_only=True)
class AgentLoopResult:
    answer: str
    completed_step_ids: tuple[str, ...]
    budget: BudgetSnapshot


async def run_agent_loop(
    *,
    execution: AgentExecutionContext,
    limits: BudgetLimits,
    handlers: Mapping[str, ToolHandler],
    count_tokens: Callable[[ModelRequest], int],
    respond: Callable[[ModelRequest], Awaitable[str]],
    verify_effect: Callable[[AgentExecutionContext, PlanStep, ToolDecision, ToolSuccess], bool],
    long_term_memory: LongTermMemory | None = None,
) -> AgentLoopResult:
    """Run one plan with sequential admissions and application-verified effects."""
    budget = ExecutionBudget(execution=execution, limits=limits)
    input_tokens = 0

    def capture_count(request: ModelRequest) -> int:
        nonlocal input_tokens
        input_tokens = count_tokens(request)
        return input_tokens

    async def ask_model(request: ModelRequest) -> tuple[str, frozenset[str]]:
        # The responder can mutate its request, so retain the original offer locally.
        advertised_names = frozenset(tool["name"] for tool in request["tools"])
        denial = budget.admit_model(input_tokens=input_tokens)
        if denial is not None:
            raise RuntimeError(f"Model admission denied: {denial}")
        return await respond(request), advertised_names

    planning_context = replace(
        execution.context, facts=(*execution.context.facts, _PLAN_INSTRUCTION)
    )
    planning_request = build_model_request(
        planning_context,
        granted_permissions=execution.get_grants(),
        context_window_tokens=execution.context_window_tokens,
        reserved_output_tokens=execution.reserved_output_tokens,
        count_tokens=capture_count,
    )
    response, _ = await ask_model(planning_request)
    plan = parse_execution_plan(response)
    memory = ShortTermMemory(execution=execution, plan=plan)
    steps_by_id = {step.step_id: step for step in plan.steps}

    while len(memory.progress.completed_step_ids) < len(plan.steps):
        ready = memory.progress.ready_step_ids
        if not ready:
            raise RuntimeError("Plan has incomplete steps and no ready work")
        step = steps_by_id[ready[0]]
        request = memory.build_request(
            count_tokens=capture_count,
            long_term_memory=long_term_memory,
            request_instruction=(
                f"Action phase. Selected step: {step.step_id}. "
                'Return {"kind":"tool","name":"...","arguments":{...}} '
                'or {"kind":"blocked","reason":"..."} as JSON. '
                f"Selected step instruction: {step.instruction}"
            ),
        )
        response, advertised_names = await ask_model(request)
        decision = parse_agent_decision(response)
        if isinstance(decision, FinalDecision):
            raise RuntimeError("Final decision before all steps were verified")
        if isinstance(decision, BlockedDecision):
            raise RuntimeError("Model reported blocked work")

        denial = budget.admit_tool(decision=decision)
        if denial is not None:
            raise RuntimeError(f"Tool admission denied: {denial}")
        if decision.name in advertised_names:
            outcome = await dispatch_tool_result(
                decision.name,
                decision.arguments,
                handlers=handlers,
                granted_permissions=execution.get_grants(),
            )
        else:
            outcome = tool_failure("TOOL_UNAVAILABLE")
        if outcome["ok"] is False:
            memory.record_tool(step_id=step.step_id, outcome=outcome, completed=False)
            raise RuntimeError(f"Tool call failed: {outcome['error']['code']}")

        verified = verify_effect(execution, step, decision, outcome)
        memory.record_tool(step_id=step.step_id, outcome=outcome, completed=verified is True)
        if type(verified) is not bool:
            raise TypeError("Effect verifier must return bool")
        if not verified:
            raise RuntimeError("Tool effect was not verified")

    final_request = memory.build_request(
        count_tokens=capture_count,
        long_term_memory=long_term_memory,
        request_instruction=_FINAL_INSTRUCTION,
    )
    response, _ = await ask_model(final_request)
    final = parse_agent_decision(response)
    if isinstance(final, BlockedDecision):
        raise RuntimeError("Model reported blocked work")
    if isinstance(final, ToolDecision):
        raise RuntimeError("Tool proposal after all steps were verified")
    return AgentLoopResult(
        answer=final.answer,
        completed_step_ids=memory.progress.completed_step_ids,
        budget=budget.snapshot,
    )
