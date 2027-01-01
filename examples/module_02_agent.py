import asyncio
import json
import sys
from collections.abc import Awaitable, Callable, Sequence
from dataclasses import dataclass, replace
from typing import TypedDict
from uuid import uuid4

from pydantic import BaseModel

from moonlight.protocol.agent_decision import ToolDecision
from moonlight.protocol.execution_plan import PlanStep
from moonlight.protocol.model_request import ModelRequest
from moonlight.runtime.agent_loop import (
    AgentLoopCancelled,
    AgentLoopReason,
    AgentLoopResult,
    AgentLoopStatus,
    run_agent_loop,
)
from moonlight.runtime.execution_budget import BudgetLimits, StopReason
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.long_term_memory import LongTermMemory
from moonlight.tools.schemas import CreateTaskArgs
from moonlight.tools.tool_dispatcher import ToolErrorCode, ToolSuccess


def matches_fresh_write(
    records: Sequence[CreateTaskArgs], position: int, expected: CreateTaskArgs
) -> bool:
    return len(records) == position + 1 and records[position] == expected


def _bound_offline_responder(
    respond: Callable[[ModelRequest], Awaitable[str]], output_allowance: int
) -> Callable[[ModelRequest], Awaitable[str]]:
    async def respond_within_allowance(request: ModelRequest) -> str:
        reply = await respond(request)
        if len(reply) > output_allowance:
            raise ValueError("Offline reply exceeds its output allowance")
        return reply

    return respond_within_allowance


async def checkpoint() -> dict[str, object]:
    scope = ("checkpoint", "authentication", "plan-authentication", "planning.planner")
    run_id, project_id, task_id, agent_id = scope

    def read_permissions(run: str, project: str, task: str, agent: str) -> frozenset[str]:
        if (run, project, task, agent) == scope:
            return frozenset({"tasks:create"})
        return frozenset()

    execution = AgentExecutionContext(
        run_id=run_id,
        project_id=project_id,
        task_id=task_id,
        agent_id=agent_id,
        objective="Plan a user authentication feature",
        assignment="Create requirements and verification planning tasks in prerequisite order.",
        facts=("Use synthetic planning data for the offline checkpoint.",),
        context_window_tokens=8_000,
        reserved_output_tokens=512,
        read_allowed_permissions=read_permissions,
    )
    limits = BudgetLimits(
        max_steps=6,
        max_tokens=32_000,
        max_cost_units=64_000,
        max_duration_ns=30_000_000_000,
        max_consecutive_tool_calls=1,
        input_cost_per_token=1,
        output_cost_per_token=2,
    )
    expected = {
        "requirements": CreateTaskArgs(
            title="Define authentication requirements",
            description="Document sign-in, sign-out, and account recovery requirements.",
            department="planning",
            priority="high",
        ),
        "verification": CreateTaskArgs(
            title="Plan authentication verification",
            description="Plan checks for the documented authentication requirements.",
            department="quality",
            priority="normal",
        ),
    }
    plan_response = json.dumps(
        {
            "steps": [
                {
                    "step_id": "requirements",
                    "instruction": "Create the authentication requirements task.",
                    "depends_on": [],
                },
                {
                    "step_id": "verification",
                    "instruction": "Create the dependent authentication verification task.",
                    "depends_on": ["requirements"],
                },
            ]
        }
    )
    responses = (
        plan_response,
        *(
            json.dumps({"kind": "tool", "name": "create_task", "arguments": task.model_dump()})
            for task in expected.values()
        ),
        json.dumps({"kind": "final", "answer": "Created both authentication planning tasks."}),
    )
    records: list[CreateTaskArgs] = []
    model_calls = 0
    handler_calls = 0
    write_position = 0

    async def respond(request: ModelRequest) -> str:
        nonlocal model_calls, write_position
        reply_index = model_calls
        model_calls += 1
        if reply_index == 2:
            facts = request["task"]["facts"]
            observation = (
                'Step requirements | action=tool | observation={"ok":true} | completed=true'
            )
            if "Completed steps: requirements" not in facts or observation not in facts:
                raise RuntimeError(
                    "First verified effect is missing from the second action request"
                )
        write_position = len(records)
        return responses[reply_index]

    async def create_task(args: BaseModel) -> dict[str, bool]:
        nonlocal handler_calls
        handler_calls += 1
        if not isinstance(args, CreateTaskArgs):
            raise TypeError("Expected validated task arguments")
        records.append(args)
        return {"recorded": True}

    def verify_effect(
        bound_execution: AgentExecutionContext,
        step: PlanStep,
        call: ToolDecision,
        _outcome: ToolSuccess,
    ) -> bool:
        expected_task = expected.get(step.step_id)
        return (
            bound_execution is execution
            and call.name == "create_task"
            and expected_task is not None
            and matches_fresh_write(records, write_position, expected_task)
        )

    def count_tokens(request: ModelRequest) -> int:
        # Serialized character count is a deterministic proxy for this offline fixture.
        return len(json.dumps(request))

    result = await run_agent_loop(
        execution=execution,
        limits=limits,
        handlers={"create_task": create_task},
        count_tokens=count_tokens,
        respond=_bound_offline_responder(respond, execution.reserved_output_tokens),
        verify_effect=verify_effect,
    )
    if (
        result.status != "completed"
        or result.completed_step_ids != tuple(expected)
        or records != list(expected.values())
        or model_calls != 4
        or handler_calls != 2
        or result.budget.steps != 6
    ):
        raise RuntimeError("Unexpected checkpoint evidence")
    return {
        "completed_step_ids": result.completed_step_ids,
        "records": [record.model_dump() for record in records],
        "model_calls": model_calls,
        "handler_calls": handler_calls,
        "admitted_steps": result.budget.steps,
    }


_AGENT = "planning.planner"
_PROJECT = "authentication"
_OBJECTIVE = "Plan a user authentication feature"
_ASSIGNMENT = "Create design, API, UI, and review planning tasks in prerequisite order."
_BASE_FACT = "Use synthetic planning data for the offline demonstration."
_APPROVED_FACT = "T12_APPROVED_FACT: The planning team uses synthetic session examples."
_PRIVATE_MARKER = "T12_PRIVATE_FIXTURE"
_FINAL_ANSWER = "T12_FINAL_ANSWER: Created the four authentication planning tasks."
_RESERVE = 512
_WAIT_SECONDS = 2
_GRANT = frozenset({"tasks:create"})
_LIMITS = BudgetLimits(
    max_steps=10,
    max_tokens=80_000,
    max_cost_units=160_000,
    max_duration_ns=30_000_000_000,
    max_consecutive_tool_calls=1,
    input_cost_per_token=1,
    output_cost_per_token=2,
)

_PLAN: dict[str, tuple[str, tuple[str, ...]]] = {
    "design": ("Create the authentication design task.", ()),
    "api": ("Create the authentication API planning task.", ("design",)),
    "ui": ("Create the authentication UI planning task.", ("design",)),
    "review": ("Create the joint authentication review task.", ("api", "ui")),
}
_STEP_IDS = tuple(_PLAN)
_TASKS = {
    "design": CreateTaskArgs(
        title="Design authentication",
        description="Define sign-in and session requirements.",
        department="planning",
        priority="high",
    ),
    "api": CreateTaskArgs(
        title="Plan authentication API",
        description="Specify sign-in and session endpoints.",
        department="engineering",
        priority="high",
    ),
    "ui": CreateTaskArgs(
        title="Plan authentication UI",
        description="Specify sign-in forms and error states.",
        department="engineering",
        priority="normal",
    ),
    "review": CreateTaskArgs(
        title="Plan authentication review",
        description="Check API and UI against the agreed design.",
        department="quality",
        priority="normal",
    ),
}


class DemonstrationRow(TypedDict):
    scenario: str
    status: AgentLoopStatus
    reason: AgentLoopReason
    tool_error_code: ToolErrorCode | None
    stop_reason: StopReason | None
    completed_step_ids: list[str]
    records: list[dict[str, object]]
    model_calls: int
    handler_calls: int
    verifier_calls: int
    admitted_steps: int
    tokens: int
    cost_units: int
    knowledge_seen: bool


@dataclass(frozen=True)
class _ReservationEvidence:
    scenario: str
    input_lengths: tuple[int, ...]
    output_allowance: int


@dataclass(frozen=True)
class _Expected:
    status: AgentLoopStatus
    reason: AgentLoopReason
    trace: tuple[str, ...]
    admissions: int
    completed: int = 0
    interrupted_write: bool = False
    tool_error: ToolErrorCode | None = None
    stop: StopReason | None = None


_COUNT = ("grant", "count")
_MODEL = (*_COUNT, "model")
_WRITE = ("grant", "handle", "write")
_ACTION = (*_MODEL, *_WRITE, "verify")
_FIRST_ACTION = (*_MODEL, *_MODEL)
_SECOND_ACTION = (*_MODEL, *_ACTION, *_MODEL)
_EXPECTED = {
    "success": _Expected("completed", "final_answer", _MODEL + _ACTION * 4 + _MODEL, 10, 4),
    "other_project": _Expected("failed", "request_failed", _MODEL, 1),
    "unknown_prerequisite": _Expected("failed", "invalid_plan", _MODEL, 1),
    "cycle": _Expected("failed", "invalid_plan", _MODEL, 1),
    "early_final": _Expected("failed", "premature_final", _SECOND_ACTION, 4, 1),
    "hidden": _Expected(
        "failed",
        "tool_error",
        (*_MODEL, "no grant", "count", "model"),
        3,
        tool_error="TOOL_UNAVAILABLE",
    ),
    "revoked": _Expected(
        "failed", "tool_error", (*_FIRST_ACTION, "no grant"), 3, tool_error="TOOL_UNAVAILABLE"
    ),
    "invalid_arguments": _Expected(
        "failed", "tool_error", (*_FIRST_ACTION, "grant"), 3, tool_error="INVALID_ARGUMENTS"
    ),
    "malformed": _Expected("failed", "invalid_decision", _FIRST_ACTION, 2),
    "blocked": _Expected("blocked", "model_blocked", _FIRST_ACTION, 2),
    "tool_failure": _Expected(
        "failed", "tool_error", (*_FIRST_ACTION, "grant", "handle"), 3, tool_error="TOOL_FAILED"
    ),
    "missing_effect": _Expected(
        "failed",
        "effect_unverified",
        _MODEL + _ACTION * 2 + (*_MODEL, "grant", "handle", "verify"),
        7,
        2,
    ),
    "oversized": _Expected("failed", "request_failed", _COUNT, 0),
    "steps": _Expected("budget_exhausted", "budget_denied", _FIRST_ACTION, 2, stop="steps"),
    "tokens": _Expected("budget_exhausted", "budget_denied", _COUNT, 0, stop="tokens"),
    "cost": _Expected("budget_exhausted", "budget_denied", _COUNT, 0, stop="cost"),
    "duration": _Expected("budget_exhausted", "budget_denied", _MODEL + _COUNT, 1, stop="duration"),
    "repetition": _Expected(
        "budget_exhausted", "budget_denied", _SECOND_ACTION, 4, 1, stop="repetition"
    ),
    "cancelled": _Expected(
        "cancelled", "cancelled", _FIRST_ACTION + _WRITE, 3, interrupted_write=True
    ),
}


def _scope(scenario: str) -> tuple[str, str, str, str]:
    project = "foreign-authentication" if scenario == "other_project" else _PROJECT
    return (f"demonstrate-{scenario}-{uuid4().hex}", project, "plan-authentication", _AGENT)


def _execution(
    scope: tuple[str, str, str, str],
    read_permissions: Callable[[str, str, str, str], frozenset[str]],
    *,
    window: int = 8_000,
) -> AgentExecutionContext:
    run, project, task, agent = scope
    return AgentExecutionContext(
        run_id=run,
        project_id=project,
        task_id=task,
        agent_id=agent,
        objective=_OBJECTIVE,
        assignment=_ASSIGNMENT,
        facts=(_BASE_FACT,),
        context_window_tokens=window,
        reserved_output_tokens=_RESERVE,
        read_allowed_permissions=read_permissions,
    )


def _plan_reply(scenario: str) -> str:
    step_ids = ("design", "api", "review", "ui") if scenario == "missing_effect" else _STEP_IDS
    dependencies = {step_id: _PLAN[step_id][1] for step_id in step_ids}
    if scenario == "unknown_prerequisite":
        dependencies["design"] = ("unknown",)
    elif scenario == "cycle":
        dependencies["design"] = ("review",)
    return json.dumps(
        {
            "steps": [
                {
                    "step_id": step_id,
                    "instruction": _PLAN[step_id][0],
                    "depends_on": dependencies[step_id],
                }
                for step_id in step_ids
            ]
        }
    )


def _matches_request(request: ModelRequest, index: int, scenario: str, serialized: str) -> bool:
    task = request["task"]
    facts = task["facts"]
    if not facts or index > len(_STEP_IDS) + 1:
        return False
    prior = _STEP_IDS[: max(0, index - 1)]
    expected_facts = [_BASE_FACT]
    sees_knowledge = scenario == "success" and index > 0
    if sees_knowledge:
        expected_facts.append(f"Project knowledge: {_APPROVED_FACT}")
    if prior:
        expected_facts.append("Completed steps: " + ",".join(prior))
        expected_facts.extend(
            f'Step {step_id} | action=tool | observation={{"ok":true}} | completed=true'
            for step_id in prior
        )
    instruction = facts[-1]
    if index == 0:
        instruction_matches = instruction.startswith("Planning phase. ")
    elif index == len(_STEP_IDS) + 1:
        instruction_matches = instruction.startswith("Final phase. ")
    else:
        step_id = _STEP_IDS[index - 1]
        instruction_matches = instruction.startswith(
            f"Action phase. Selected step: {step_id}. "
        ) and instruction.endswith(f"Selected step instruction: {_PLAN[step_id][0]}")
    tool_names = [] if scenario == "hidden" and index == 1 else ["create_task"]
    return (
        instruction_matches
        and facts[:-1] == expected_facts
        and [tool["name"] for tool in request["tools"]] == tool_names
        and task["objective"] == _OBJECTIVE
        and task["assignment"] == _ASSIGNMENT
        and _PRIVATE_MARKER not in serialized
        and _FINAL_ANSWER not in serialized
        and serialized.count(_APPROVED_FACT) == int(sees_knowledge)
    )


async def _cancel_after_write(
    run: Callable[[], Awaitable[AgentLoopResult]], written: asyncio.Event
) -> AgentLoopResult:
    evidence: list[AgentLoopResult] = []

    async def capture() -> AgentLoopResult:
        try:
            return await run()
        except AgentLoopCancelled as error:
            evidence.append(error.result)
            raise

    child = asyncio.create_task(capture())
    try:
        await asyncio.wait_for(written.wait(), timeout=_WAIT_SECONDS)
        child.cancel()
        # Waiting for completion keeps controller cancellation distinct from child cancellation.
        done, _ = await asyncio.wait({child}, timeout=_WAIT_SECONDS)
        if child not in done or not child.cancelled() or len(evidence) != 1:
            raise RuntimeError("Expected interrupted write and child cancellation")
        return evidence[0]
    finally:
        if not child.done():
            child.cancel()
            await asyncio.wait({child}, timeout=_WAIT_SECONDS)
        if child.done() and not child.cancelled():
            child.exception()


async def _run_scenario(
    scenario: str, store: LongTermMemory
) -> tuple[DemonstrationRow, _ReservationEvidence]:
    scope = _scope(scenario)
    trace: list[str] = []
    discrepancies: list[str] = []
    counted: list[str] = []
    delivered: list[str] = []
    records: list[CreateTaskArgs] = []
    allowed = True
    clock = 0
    written = asyncio.Event()
    suspended = asyncio.Event()
    selected_step = ""
    write_position = 0

    def read_permissions(run: str, project: str, task: str, agent: str) -> frozenset[str]:
        if (run, project, task, agent) != scope:
            discrepancies.append("permission scope")
            return frozenset()
        trace.append("grant" if allowed else "no grant")
        return _GRANT if allowed else frozenset()

    execution = _execution(
        scope, read_permissions, window=513 if scenario == "oversized" else 8_000
    )
    if scenario == "other_project":
        try:
            store.recall(execution=execution)
        except PermissionError:
            pass
        else:
            raise RuntimeError("Foreign knowledge recall succeeded")

    def count_tokens(request: ModelRequest) -> int:
        index = len(counted)
        serialized = json.dumps(request)
        trace.append("count")
        counted.append(serialized)
        if not _matches_request(request, index, scenario, serialized):
            discrepancies.append("counted request")
        return len(serialized)

    async def respond(request: ModelRequest) -> str:
        nonlocal allowed, clock, selected_step, write_position
        index = len(delivered)
        trace.append("model")
        serialized = json.dumps(request)
        delivered.append(serialized)
        if counted != delivered or not _matches_request(request, index, scenario, serialized):
            discrepancies.append("delivered request")
            raise RuntimeError("Unexpected model request")
        if index == 0:
            allowed = scenario != "hidden"
            if scenario == "duration":
                clock = _LIMITS.max_duration_ns
            return _plan_reply(scenario)
        if index == len(_STEP_IDS) + 1 or (scenario == "early_final" and index == 2):
            return json.dumps({"kind": "final", "answer": _FINAL_ANSWER})
        selected_step = _STEP_IDS[index - 1]
        if scenario == "blocked":
            return json.dumps({"kind": "blocked", "reason": f"{_PRIVATE_MARKER} blocked reason"})
        if scenario == "malformed":
            return json.dumps({"kind": "tool", "name": "create_task"})
        if scenario in ("hidden", "revoked"):
            allowed = scenario == "hidden"
        write_position = len(records)
        task_id = "design" if scenario == "repetition" else selected_step
        arguments = _TASKS[task_id].model_dump()
        if scenario == "invalid_arguments":
            arguments["private"] = _PRIVATE_MARKER
        return json.dumps({"kind": "tool", "name": "create_task", "arguments": arguments})

    async def create_task(args: BaseModel) -> dict[str, str]:
        trace.append("handle")
        if not isinstance(args, CreateTaskArgs) or args != _TASKS.get(selected_step):
            discrepancies.append("handler arguments")
            raise TypeError("Unexpected validated task arguments")
        if scenario == "tool_failure":
            raise RuntimeError(f"{_PRIVATE_MARKER} handler fault")
        if scenario != "missing_effect" or selected_step != "ui":
            records.append(args)
            trace.append("write")
        if scenario == "cancelled":
            written.set()
            # The write is visible while the handler is suspended before its acknowledgment.
            await suspended.wait()
        return {"receipt": _PRIVATE_MARKER}

    def verify_effect(
        bound_execution: AgentExecutionContext,
        step: PlanStep,
        call: ToolDecision,
        outcome: ToolSuccess,
    ) -> bool:
        trace.append("verify")
        if (
            bound_execution is not execution
            or step.step_id != selected_step
            or (step.instruction, step.depends_on) != _PLAN.get(selected_step)
            or call.name != "create_task"
            or outcome["result"] != {"receipt": _PRIVATE_MARKER}
        ):
            discrepancies.append("effect binding")
            return False
        return matches_fresh_write(records, write_position, _TASKS[selected_step])

    limits = _LIMITS
    if scenario == "steps":
        limits = replace(limits, max_steps=2)
    elif scenario == "tokens":
        limits = replace(limits, max_tokens=1)
    elif scenario == "cost":
        limits = replace(limits, max_cost_units=1)

    async def run() -> AgentLoopResult:
        return await run_agent_loop(
            execution=execution,
            limits=limits,
            handlers={"create_task": create_task},
            count_tokens=count_tokens,
            respond=_bound_offline_responder(respond, execution.reserved_output_tokens),
            verify_effect=verify_effect,
            long_term_memory=store if scenario in ("success", "other_project") else None,
            clock_ns=lambda: clock,
        )

    result = await _cancel_after_write(run, written) if scenario == "cancelled" else await run()
    expected_answer = _FINAL_ANSWER if result.status == "completed" else None
    if (
        discrepancies
        or tuple(trace) != _EXPECTED[scenario].trace
        or result.answer != expected_answer
    ):
        raise RuntimeError("Unexpected demonstration call sequence or evidence")

    # Model entry and the matched count identify admitted requests. Denied builds can still be counted.
    model_calls = len(delivered)
    input_lengths = tuple(len(request) for request in counted[:model_calls])
    input_total = sum(input_lengths)
    budget = result.budget
    output_allowance = execution.reserved_output_tokens
    reserved_output = output_allowance * model_calls
    if (
        budget.tokens != input_total + reserved_output
        or budget.cost_units != input_total + 2 * reserved_output
    ):
        raise RuntimeError("Unexpected demonstration reservations")

    row: DemonstrationRow = {
        "scenario": scenario,
        "status": result.status,
        "reason": result.reason,
        "tool_error_code": result.tool_error_code,
        "stop_reason": budget.stop_reason,
        "completed_step_ids": list(result.completed_step_ids),
        "records": [record.model_dump() for record in records],
        "model_calls": model_calls,
        "handler_calls": trace.count("handle"),
        "verifier_calls": trace.count("verify"),
        "admitted_steps": budget.steps,
        "tokens": budget.tokens,
        "cost_units": budget.cost_units,
        "knowledge_seen": any(_APPROVED_FACT in request for request in delivered),
    }
    return row, _ReservationEvidence(scenario, input_lengths, output_allowance)


async def _collect_demonstration() -> tuple[list[DemonstrationRow], list[_ReservationEvidence]]:
    source = _execution(
        _scope("knowledge-source"), lambda _run, _project, _task, _agent: frozenset()
    )
    store = LongTermMemory(execution=source)
    store.remember(execution=source, fact=_APPROVED_FACT, approved=True)
    rows: list[DemonstrationRow] = []
    evidence: list[_ReservationEvidence] = []
    for scenario in _EXPECTED:
        row, reservations = await _run_scenario(scenario, store)
        rows.append(row)
        evidence.append(reservations)
    return rows, evidence


async def demonstrate() -> list[DemonstrationRow]:
    rows, evidence = await _collect_demonstration()
    _validate_report(rows, evidence)
    return rows


def _validate_report(
    rows: Sequence[DemonstrationRow], evidence: Sequence[_ReservationEvidence]
) -> None:
    scenarios = list(_EXPECTED)
    if [row["scenario"] for row in rows] != scenarios:
        raise RuntimeError("Unexpected demonstration scenarios")
    if [reservations.scenario for reservations in evidence] != scenarios:
        raise RuntimeError("Unexpected demonstration reservation evidence")
    for row, reservations in zip(rows, evidence, strict=True):
        scenario = row["scenario"]
        expected = _EXPECTED[scenario]
        record_ids = _STEP_IDS[: expected.completed + int(expected.interrupted_write)]
        model_calls = expected.trace.count("model")
        if (
            len(reservations.input_lengths) != model_calls
            or any(type(length) is not int or length <= 0 for length in reservations.input_lengths)
            or type(reservations.output_allowance) is not int
            or reservations.output_allowance <= 0
        ):
            raise RuntimeError("Unexpected demonstration reservation evidence")
        input_total = sum(reservations.input_lengths)
        reserved_output = reservations.output_allowance * len(reservations.input_lengths)
        counters = (
            row["model_calls"],
            row["handler_calls"],
            row["verifier_calls"],
            row["admitted_steps"],
            row["tokens"],
            row["cost_units"],
        )
        if (
            row.keys() != DemonstrationRow.__required_keys__
            or any(type(value) is not int or value < 0 for value in counters)
            or row["status"] != expected.status
            or row["reason"] != expected.reason
            or row["tool_error_code"] != expected.tool_error
            or row["stop_reason"] != expected.stop
            or row["completed_step_ids"] != list(_STEP_IDS[: expected.completed])
            or row["records"] != [_TASKS[step_id].model_dump() for step_id in record_ids]
            or row["model_calls"] != model_calls
            or row["handler_calls"] != expected.trace.count("handle")
            or row["verifier_calls"] != expected.trace.count("verify")
            or row["admitted_steps"] != expected.admissions
            or row["knowledge_seen"] is not (scenario == "success")
            or row["tokens"] != input_total + reserved_output
            or row["cost_units"] != input_total + 2 * reserved_output
        ):
            raise RuntimeError("Unexpected demonstration report evidence")


def main(args: Sequence[str]) -> int:
    match tuple(args):
        case ("checkpoint",):
            try:
                evidence = asyncio.run(checkpoint())
            except Exception:
                print("Checkpoint failed.", file=sys.stderr)
                return 1
            print(json.dumps(evidence))
        case ("demonstrate",):
            try:
                rows = asyncio.run(demonstrate())
                output = json.dumps(rows, separators=(",", ":"))
                if any(
                    value in output for value in (_PRIVATE_MARKER, _APPROVED_FACT, _FINAL_ANSWER)
                ):
                    raise RuntimeError("Unexpected private demonstration data")
            except Exception:
                print("Demonstration failed.", file=sys.stderr)
                return 1
            print(output)
        case _:
            print(
                "Usage: python examples/module_02_agent.py {checkpoint|demonstrate}",
                file=sys.stderr,
            )
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
