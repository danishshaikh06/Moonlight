"""Agent Loop

Main execution controller that manages an agent's complete lifecycle.
It coordinates planning, execution, tool calls, memory, verification, and final response generation.

Main workflow:
Ask the LLM to generate an execution plan.
Validate the generated plan.
Select a ready step based on dependencies.
Ask the LLM which tool to use for that step.
Check execution budgets and permissions.
Dispatch the tool and execute its handler.
Verify whether the action actually succeeded.
Update short-term memory and completed steps.
Repeat until all steps are completed.
Ask the LLM to generate the final answer.

Example execution plan: { "steps": [ { "step_id": "step_1", "instruction": "Inspect authentication", "depends_on": [] }, { "step_id": "step_2", "instruction": "Implement JWT authentication", "depends_on": ["step_1"] } ] }

Example final result: { "status": "completed", "reason": "final_answer", "answer": "JWT authentication implemented successfully." }

The loop also handles failures, blocked steps, cancellation, invalid decisions, and exhausted execution budgets.
Tool success alone does not mark a step complete. The application must independently verify the effect before progress is updated."""

import asyncio
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, replace
from typing import Literal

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
    ToolErrorCode,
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

AgentLoopStatus = Literal["completed", "blocked", "cancelled", "failed", "budget_exhausted"]
AgentLoopReason = Literal[
    "final_answer",
    "model_blocked",
    "no_ready_step",
    "invalid_plan",
    "invalid_decision",
    "premature_final",
    "unexpected_tool",
    "request_failed",
    "model_failed",
    "budget_denied",
    "tool_error",
    "effect_unverified",
    "verifier_failed",
    "dependency_failed",
    "cancelled",
]


@dataclass(frozen=True, kw_only=True)
class AgentLoopResult:
    """Terminal evidence for an initialized run, with untrusted final answer text."""

    status: AgentLoopStatus
    reason: AgentLoopReason
    answer: str | None
    completed_step_ids: tuple[str, ...]
    budget: BudgetSnapshot
    tool_error_code: ToolErrorCode | None


class AgentLoopCancelled(asyncio.CancelledError):
    """Cancellation carrying evidence for a caller at the immediate loop boundary."""

    def __init__(self, result: AgentLoopResult) -> None:
        super().__init__("Agent loop cancelled")
        self.result: AgentLoopResult = result


async def run_agent_loop(
    *,
    execution: AgentExecutionContext,
    limits: BudgetLimits,
    handlers: Mapping[str, ToolHandler],
    count_tokens: Callable[[ModelRequest], int],
    respond: Callable[[ModelRequest], Awaitable[str]],
    verify_effect: Callable[[AgentExecutionContext, PlanStep, ToolDecision, ToolSuccess], bool],
    long_term_memory: LongTermMemory | None = None,
    clock_ns: Callable[[], int] = time.monotonic_ns,
) -> AgentLoopResult:
    """Run one plan with sequential admissions and application-verified effects.

    Callers must bind the responder to the execution's output allowance in
    units compatible with request counting. The loop charges the full output
    reservation at admission and reports reservations in its budget snapshot.
    A live adapter must enforce the generation cap in provider tokens.

    Duration is checked at admission. Cancellation delivered after budget setup
    propagates as AgentLoopCancelled, with evidence at the immediate loop boundary.
    """
    budget = ExecutionBudget(execution=execution, limits=limits, clock_ns=clock_ns)
    completed_step_ids: tuple[str, ...] = ()
    input_tokens = 0

    def result(
        status: AgentLoopStatus,
        reason: AgentLoopReason,
        *,
        answer: str | None = None,
        tool_error_code: ToolErrorCode | None = None,
    ) -> AgentLoopResult:
        return AgentLoopResult(
            status=status,
            reason=reason,
            answer=answer,
            completed_step_ids=completed_step_ids,
            budget=budget.snapshot,
            tool_error_code=tool_error_code,
        )

    def capture_count(request: ModelRequest) -> int:
        nonlocal input_tokens
        input_tokens = count_tokens(request)
        return input_tokens

    async def ask_model(
        build_request: Callable[[], ModelRequest],
    ) -> tuple[str, frozenset[str]] | AgentLoopResult:
        try:
            request = build_request()
        except Exception:
            return result("failed", "request_failed")
        # The responder can mutate its request, so retain the original offer locally.
        advertised_names = frozenset(tool["name"] for tool in request["tools"])
        denial = budget.admit_model(input_tokens=input_tokens)
        if denial is not None:
            return result("budget_exhausted", "budget_denied")
        try:
            return await respond(request), advertised_names
        except Exception:
            return result("failed", "model_failed")

    def build_planning_request() -> ModelRequest:
        planning_context = replace(
            execution.context, facts=(*execution.context.facts, _PLAN_INSTRUCTION)
        )
        return build_model_request(
            planning_context,
            granted_permissions=execution.get_grants(),
            context_window_tokens=execution.context_window_tokens,
            reserved_output_tokens=execution.reserved_output_tokens,
            count_tokens=capture_count,
        )

    try:
        planning = await ask_model(build_planning_request)
        if isinstance(planning, AgentLoopResult):
            return planning
        try:
            plan = parse_execution_plan(planning[0])
        except ValueError:
            return result("failed", "invalid_plan")
        memory = ShortTermMemory(execution=execution, plan=plan)
        steps_by_id = {step.step_id: step for step in plan.steps}

        while len(completed_step_ids) < len(plan.steps):
            ready = memory.progress.ready_step_ids
            if not ready:
                return result("blocked", "no_ready_step")
            step = steps_by_id[ready[0]]
            instruction = (
                f"Action phase. Selected step: {step.step_id}. "
                'Return {"kind":"tool","name":"...","arguments":{...}} '
                'or {"kind":"blocked","reason":"..."} as JSON. '
                f"Selected step instruction: {step.instruction}"
            )
            action = await ask_model(
                lambda: memory.build_request(
                    count_tokens=capture_count,
                    long_term_memory=long_term_memory,
                    request_instruction=instruction,
                )
            )
            if isinstance(action, AgentLoopResult):
                return action
            response, advertised_names = action
            try:
                decision = parse_agent_decision(response)
            except ValueError:
                return result("failed", "invalid_decision")
            if isinstance(decision, FinalDecision):
                return result("failed", "premature_final")
            if isinstance(decision, BlockedDecision):
                return result("blocked", "model_blocked")

            denial = budget.admit_tool(decision=decision)
            if denial is not None:
                return result("budget_exhausted", "budget_denied")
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
                return result("failed", "tool_error", tool_error_code=outcome["error"]["code"])

            try:
                verified = verify_effect(execution, step, decision, outcome)
            except Exception:
                return result("failed", "verifier_failed")
            memory.record_tool(step_id=step.step_id, outcome=outcome, completed=verified is True)
            if verified is True:
                completed_step_ids = memory.progress.completed_step_ids
            elif verified is False:
                return result("failed", "effect_unverified")
            else:
                return result("failed", "verifier_failed")

        final_reply = await ask_model(
            lambda: memory.build_request(
                count_tokens=capture_count,
                long_term_memory=long_term_memory,
                request_instruction=_FINAL_INSTRUCTION,
            )
        )
        if isinstance(final_reply, AgentLoopResult):
            return final_reply
        try:
            final = parse_agent_decision(final_reply[0])
        except ValueError:
            return result("failed", "invalid_decision")
        if isinstance(final, BlockedDecision):
            return result("blocked", "model_blocked")
        if isinstance(final, ToolDecision):
            return result("failed", "unexpected_tool")
        return result("completed", "final_answer", answer=final.answer)
    except asyncio.CancelledError:
        raise AgentLoopCancelled(result("cancelled", "cancelled")) from None
    except Exception:
        return result("failed", "dependency_failed")
