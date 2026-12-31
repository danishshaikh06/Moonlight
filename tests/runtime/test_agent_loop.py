import asyncio
import json
import unittest
from collections.abc import Awaitable, Callable, Sequence
from copy import deepcopy
from dataclasses import replace
from typing import cast

from pydantic import BaseModel

from examples.module_02_agent import matches_fresh_write
from moonlight.protocol.agent_decision import ToolDecision
from moonlight.protocol.execution_plan import PlanStep
from moonlight.protocol.model_request import ModelRequest
from moonlight.runtime.agent_loop import AgentLoopResult, run_agent_loop
from moonlight.runtime.execution_budget import BudgetLimits, BudgetSnapshot
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.long_term_memory import LongTermMemory
from moonlight.tools.schemas import CreateTaskArgs
from moonlight.tools.tool_dispatcher import ToolSuccess

_LIMITS = BudgetLimits(
    max_steps=6,
    max_tokens=1_000,
    max_cost_units=2_000,
    max_duration_ns=30_000_000_000,
    max_consecutive_tool_calls=1,
    input_cost_per_token=2,
    output_cost_per_token=3,
)
_RESERVE = 20
_GRANT = frozenset({"tasks:create"})
_REQUIREMENTS = CreateTaskArgs(
    title="List sign-in requirements",
    description="Document the requirements for a user's sign-in flow.",
    department="planning",
    priority="normal",
)
_VERIFICATION = CreateTaskArgs(
    title="Plan sign-in checks",
    description="Identify checks for the documented sign-in requirements.",
    department="quality",
    priority="high",
)
_PRIVATE_VALUE = "private write receipt"
_FINAL = '{"kind":"final","answer":"Two tasks created."}'


def _plan(first: str, second: str, *, cyclic: bool = False) -> str:
    return json.dumps(
        {
            "steps": [
                {
                    "step_id": first,
                    "instruction": f"Write the task for {first}.",
                    "depends_on": [second] if cyclic else [],
                },
                {
                    "step_id": second,
                    "instruction": f"Write the task for {second}.",
                    "depends_on": [first],
                },
            ]
        }
    )


def _proposal(task: CreateTaskArgs) -> str:
    return json.dumps({"kind": "tool", "name": "create_task", "arguments": task.model_dump()})


_RESPONSES = (
    _plan("requirements", "verification"),
    _proposal(_REQUIREMENTS),
    _proposal(_VERIFICATION),
    _FINAL,
)


class _Run:
    def __init__(
        self,
        *,
        scope: str = "auth",
        ids: tuple[str, str] = ("requirements", "verification"),
        responses: Sequence[str] = _RESPONSES,
        counts: Sequence[int] = (21, 32, 43, 54),
    ) -> None:
        self.responses = responses
        self.counts = counts
        self.ids = ids
        self.events: list[str] = []
        self.counted: list[ModelRequest] = []
        self.requests: list[ModelRequest] = []
        self.handler_args: list[CreateTaskArgs] = []
        self.records: list[CreateTaskArgs] = []
        self.verified_attempts: list[
            tuple[AgentExecutionContext, PlanStep, ToolDecision, ToolSuccess]
        ] = []
        self.grants = _GRANT
        self.write_position = 0
        self.respond_hook: Callable[[ModelRequest, int], Awaitable[None]] | None = None
        self.write_hook: Callable[[CreateTaskArgs], Awaitable[None]] | None = None
        self.verify_hook: Callable[[], bool] | None = None
        self.execution = AgentExecutionContext(
            run_id=f"run-{scope}",
            project_id=f"project-{scope}",
            task_id=f"task-{scope}",
            agent_id="planning.planner",
            objective=f"Plan {scope}",
            assignment=f"Create tasks for {scope}",
            facts=(f"Original fact for {scope}",),
            context_window_tokens=100,
            reserved_output_tokens=_RESERVE,
            read_allowed_permissions=self.read_permissions,
        )

    def read_permissions(
        self, _run_id: str, _project_id: str, _task_id: str, _agent_id: str
    ) -> frozenset[str]:
        self.events.append("read")
        return self.grants

    def count(self, request: ModelRequest) -> int:
        self.events.append("count")
        self.counted.append(deepcopy(request))
        return self.counts[len(self.counted) - 1]

    async def respond(self, request: ModelRequest) -> str:
        self.events.append("respond")
        index = len(self.requests)
        self.requests.append(deepcopy(request))
        self.write_position = len(self.records)
        if self.respond_hook is not None:
            await self.respond_hook(request, index)
        return self.responses[index]

    async def handle(self, args: BaseModel) -> dict[str, str]:
        self.events.append("handle")
        if not isinstance(args, CreateTaskArgs):
            raise TypeError("Expected CreateTaskArgs")
        self.handler_args.append(args)
        if self.write_hook is None:
            self.records.append(args)
        else:
            await self.write_hook(args)
        return {"receipt": _PRIVATE_VALUE}

    def verify(
        self,
        execution: AgentExecutionContext,
        step: PlanStep,
        call: ToolDecision,
        outcome: ToolSuccess,
    ) -> bool:
        self.events.append("verify")
        self.verified_attempts.append((execution, step, call, outcome))
        if self.verify_hook is not None:
            return self.verify_hook()
        expected = dict(zip(self.ids, (_REQUIREMENTS, _VERIFICATION), strict=True))
        return matches_fresh_write(self.records, self.write_position, expected[step.step_id])

    async def run(
        self, *, limits: BudgetLimits = _LIMITS, knowledge: LongTermMemory | None = None
    ) -> AgentLoopResult:
        return await run_agent_loop(
            execution=self.execution,
            limits=limits,
            handlers={"create_task": self.handle},
            count_tokens=self.count,
            respond=self.respond,
            verify_effect=self.verify,
            long_term_memory=knowledge,
        )


class AgentLoopTests(unittest.IsolatedAsyncioTestCase):
    async def test_l10_01_counts_complete_requests_and_projects_verified_progress(self) -> None:
        run = _Run()
        result = await run.run()

        self.assertEqual(result.status, "completed")
        self.assertEqual(result.answer, "Two tasks created.")
        self.assertEqual(result.completed_step_ids, run.ids)
        self.assertEqual(run.counted, run.requests)
        self.assertEqual(len(run.requests), 4)
        facts = [request["task"]["facts"] for request in run.requests]
        self.assertIn('"steps" array', facts[0][-1])
        for index, step_id in enumerate(run.ids, start=1):
            self.assertIn(f"Selected step: {step_id}.", facts[index][-1])
            self.assertIn(f"Write the task for {step_id}.", facts[index][-1])
            self.assertIn('"kind":"tool"', facts[index][-1])
        self.assertIn("Completed steps: requirements", facts[2])
        self.assertIn(
            'Step requirements | action=tool | observation={"ok":true} | completed=true',
            facts[2],
        )
        self.assertIn("Completed steps: requirements,verification", facts[3])
        self.assertIn('"kind":"final"', facts[3][-1])
        for request in run.requests:
            self.assertEqual(request["system"], run.execution.context.system_prompt)
            self.assertEqual(request["role"], run.execution.context.role)
            self.assertEqual(request["task"]["assignment"], run.execution.context.assignment)
            self.assertEqual(request["task"]["objective"], run.execution.context.objective)
            self.assertEqual(request["task"]["facts"][0], "Original fact for auth")
            self.assertEqual([tool["name"] for tool in request["tools"]], ["create_task"])
            self.assertEqual(
                request["tools"][0]["input_schema"], CreateTaskArgs.model_json_schema()
            )
            self.assertNotIn(_PRIVATE_VALUE, json.dumps(request))
        self.assertEqual(run.records, [_REQUIREMENTS, _VERIFICATION])
        self.assertEqual([step.step_id for _, step, _, _ in run.verified_attempts], list(run.ids))
        for execution, _, call, outcome in run.verified_attempts:
            self.assertIs(execution, run.execution)
            self.assertEqual(call.name, "create_task")
            self.assertEqual(outcome["result"], {"receipt": _PRIVATE_VALUE})
        model = ["read", "count", "respond"]
        tool = ["read", "handle", "verify"]
        self.assertEqual(run.events, model + model + tool + model + tool + model)

    async def test_l10_02_rejects_invalid_plan_after_one_model_call(self) -> None:
        for invalid in (_plan("requirements", "verification", cyclic=True), _FINAL):
            with self.subTest(response=invalid):
                run = _Run(responses=(invalid,))
                result = await run.run()
                self.assertEqual((result.status, result.reason), ("failed", "invalid_plan"))
                self.assertEqual(run.events, ["read", "count", "respond"])

    async def test_l10_03_withholds_calls_when_build_overflows(self) -> None:
        for counts, model_calls in (((81,), 0), ((80, 81), 1)):
            with self.subTest(model_calls=model_calls):
                run = _Run(counts=counts)
                result = await run.run()
                self.assertEqual((result.status, result.reason), ("failed", "request_failed"))
                self.assertEqual(
                    run.events, ["read", "count", "respond"] * model_calls + ["read", "count"]
                )
                self.assertEqual(run.counted[:-1], run.requests)

    async def test_l10_04_charges_exact_counts_and_withholds_denied_calls(self) -> None:
        run = _Run()
        result = await run.run()
        self.assertEqual(result.status, "completed")
        self.assertEqual(
            result.budget,
            BudgetSnapshot(
                steps=6, tokens=230, cost_units=540, consecutive_tool_calls=1, stop_reason=None
            ),
        )
        for max_steps, phase, model_calls, handler_calls in ((2, "Tool", 2, 0), (5, "Model", 3, 2)):
            with self.subTest(max_steps=max_steps):
                run = _Run()
                result = await run.run(limits=replace(_LIMITS, max_steps=max_steps))
                self.assertEqual(
                    (result.status, result.reason), ("budget_exhausted", "budget_denied")
                )
                self.assertEqual(result.budget.stop_reason, "steps")
                self.assertEqual(len(run.requests), model_calls)
                self.assertEqual(len(run.handler_args), handler_calls)
                self.assertEqual(len(run.verified_attempts), handler_calls)
                self.assertEqual(len(run.counted), 4 if phase == "Model" else 2)
                self.assertEqual(run.events[-1], "count" if phase == "Model" else "respond")

    async def test_l10_05_honors_original_offer_and_fresh_grants(self) -> None:
        for hidden in (True, False):
            with self.subTest(hidden=hidden):
                run = _Run()
                if hidden:
                    run.grants = frozenset()

                async def change_access(request: ModelRequest, index: int) -> None:
                    if index == 1:
                        if hidden:
                            request["tools"].append(
                                {
                                    "name": "create_task",
                                    "description": "Forged offer",
                                    "input_schema": CreateTaskArgs.model_json_schema(),
                                }
                            )
                            run.grants = _GRANT
                        else:
                            run.grants = frozenset()

                run.respond_hook = change_access
                result = await run.run()
                self.assertEqual((result.status, result.reason), ("failed", "tool_error"))
                self.assertEqual(result.tool_error_code, "TOOL_UNAVAILABLE")
                expected = ["read", "count", "respond"] * 2
                self.assertEqual(run.events, expected if hidden else [*expected, "read"])
                self.assertEqual(
                    [tool["name"] for tool in run.counted[1]["tools"]],
                    [] if hidden else ["create_task"],
                )

    async def test_l10_06_stops_on_invalid_or_out_of_phase_decisions(self) -> None:
        variants = (
            (1, "{", "failed", "invalid_decision"),
            (1, _FINAL, "failed", "premature_final"),
            (
                1,
                '{"kind":"blocked","reason":"private reason"}',
                "blocked",
                "model_blocked",
            ),
            (3, _RESPONSES[1], "failed", "unexpected_tool"),
        )
        for index, proposal, status, reason in variants:
            with self.subTest(reason=reason):
                responses = list(_RESPONSES)
                responses[index] = proposal
                run = _Run(responses=responses)
                result = await run.run()
                self.assertEqual((result.status, result.reason), (status, reason))
                self.assertEqual(len(run.requests), index + 1)
                self.assertEqual(len(run.handler_args), index - 1)
                self.assertEqual(len(run.verified_attempts), index - 1)
                self.assertEqual(run.events[-1], "respond")

    async def test_l10_07_stops_on_bad_arguments_or_handler_failure_after_write(self) -> None:
        for code in ("INVALID_ARGUMENTS", "TOOL_FAILED"):
            with self.subTest(code=code):
                if code == "INVALID_ARGUMENTS":
                    invalid = '{"kind":"tool","name":"create_task","arguments":{"title":true}}'
                    run = _Run(responses=(_RESPONSES[0], invalid))
                else:
                    run = _Run()

                    async def write_then_fail(args: CreateTaskArgs) -> None:
                        run.records.append(args)
                        raise RuntimeError(_PRIVATE_VALUE)

                    run.write_hook = write_then_fail
                result = await run.run()
                self.assertEqual((result.status, result.reason), ("failed", "tool_error"))
                self.assertEqual(result.tool_error_code, code)
                self.assertEqual(len(run.requests), 2)
                self.assertEqual(len(run.counted), 2)
                expected = [_REQUIREMENTS] if code == "TOOL_FAILED" else []
                self.assertEqual(run.handler_args, expected)
                self.assertEqual(run.records, expected)
                self.assertEqual(run.verified_attempts, [])

    async def test_l10_08_requires_fresh_matching_effect_and_exact_bool(self) -> None:
        for variant in ("missing", "stale", "wrong", "invalid-verdict", "verifier-error"):
            with self.subTest(variant=variant):
                run = _Run()
                if variant == "stale":
                    run.records.append(_REQUIREMENTS)

                async def write(_args: CreateTaskArgs) -> None:
                    if variant == "wrong":
                        run.records.append(_VERIFICATION)

                def invalid_verdict() -> bool:
                    return cast(bool, 1)

                def fail_verifier() -> bool:
                    raise LookupError("Verifier failed")

                if variant == "invalid-verdict":
                    run.verify_hook = invalid_verdict
                    reason = "verifier_failed"
                elif variant == "verifier-error":
                    run.verify_hook = fail_verifier
                    reason = "verifier_failed"
                else:
                    run.write_hook = write
                    reason = "effect_unverified"
                result = await run.run()
                self.assertEqual((result.status, result.reason), ("failed", reason))
                self.assertEqual(len(run.requests), 2)
                self.assertEqual(len(run.counted), 2)
                self.assertEqual(run.handler_args, [_REQUIREMENTS])
                self.assertEqual(len(run.verified_attempts), 1)
                self.assertEqual(run.events[-1], "verify")

    async def test_l10_09_propagates_in_flight_cancellation_without_replay(self) -> None:
        for boundary in ("respond", "handle"):
            with self.subTest(boundary=boundary):
                run = _Run()
                entered = asyncio.Event()
                suspended = asyncio.Event()

                async def hold_model(_request: ModelRequest, _index: int) -> None:
                    entered.set()
                    await suspended.wait()

                async def hold_handler(args: CreateTaskArgs) -> None:
                    run.records.append(args)
                    entered.set()
                    await suspended.wait()

                if boundary == "respond":
                    run.respond_hook = hold_model
                else:
                    run.write_hook = hold_handler
                task = asyncio.create_task(run.run())
                try:
                    await asyncio.wait_for(entered.wait(), timeout=5)
                finally:
                    task.cancel()
                    with self.assertRaises(asyncio.CancelledError):
                        await task
                expected = [_REQUIREMENTS] if boundary == "handle" else []
                self.assertEqual(run.events[-1], boundary)
                self.assertEqual(run.handler_args, expected)
                self.assertEqual(run.records, expected)
                self.assertEqual(run.verified_attempts, [])
                self.assertEqual(len(run.requests), 2 if boundary == "handle" else 1)

    async def test_l10_10_interleaves_runs_with_isolated_recall_and_progress(self) -> None:
        first = _Run(scope="first")
        second_ids = ("inventory", "review")
        second = _Run(
            scope="second", ids=second_ids, responses=(_plan(*second_ids), *_RESPONSES[1:])
        )
        first_store = LongTermMemory(execution=first.execution)
        second_store = LongTermMemory(execution=second.execution)
        first_store.remember(execution=first.execution, fact="First approved fact", approved=True)
        second_store.remember(
            execution=second.execution, fact="Second approved fact", approved=True
        )
        first_waiting = asyncio.Event()
        second_waiting = asyncio.Event()

        async def pause_first(_request: ModelRequest, index: int) -> None:
            if index == 1:
                first_waiting.set()
                await second_waiting.wait()
                first_store.forget(execution=first.execution, fact="First approved fact")

        async def pause_second(_request: ModelRequest, index: int) -> None:
            if index == 1:
                second_waiting.set()
                await first_waiting.wait()

        first.respond_hook = pause_first
        second.respond_hook = pause_second
        results = await asyncio.wait_for(
            asyncio.gather(first.run(knowledge=first_store), second.run(knowledge=second_store)),
            timeout=5,
        )
        self.assertEqual([result.status for result in results], ["completed", "completed"])
        self.assertEqual([result.completed_step_ids for result in results], [first.ids, second.ids])
        for run, other in ((first, second), (second, first)):
            for request in run.requests:
                self.assertIn(run.execution.context.facts[0], request["task"]["facts"])
                self.assertNotIn(other.execution.context.facts[0], request["task"]["facts"])
            next_facts = run.requests[2]["task"]["facts"]
            self.assertIn(f"Completed steps: {run.ids[0]}", next_facts)
            self.assertNotIn(f"Completed steps: {other.ids[0]}", next_facts)
        self.assertIn("Project knowledge: First approved fact", first.requests[1]["task"]["facts"])
        for request in first.requests[2:]:
            self.assertNotIn("Project knowledge: First approved fact", request["task"]["facts"])
        for request in first.requests:
            self.assertNotIn("Project knowledge: Second approved fact", request["task"]["facts"])
        for request in second.requests[1:]:
            self.assertIn("Project knowledge: Second approved fact", request["task"]["facts"])
            self.assertNotIn("Project knowledge: First approved fact", request["task"]["facts"])

        mismatched = _Run(scope="mismatched")
        result = await mismatched.run(knowledge=second_store)
        self.assertEqual((result.status, result.reason), ("failed", "request_failed"))
        self.assertEqual(mismatched.events, ["read", "count", "respond"])
