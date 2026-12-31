import asyncio
import json
import unittest
from collections.abc import Awaitable, Callable
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from typing import cast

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
from moonlight.runtime.execution_budget import BudgetLimits, BudgetSnapshot, StopReason
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.long_term_memory import LongTermMemory
from moonlight.tools.schemas import CreateTaskArgs
from moonlight.tools.tool_dispatcher import ToolErrorCode, ToolSuccess

_LIMITS = BudgetLimits(
    max_steps=6,
    max_tokens=1_000,
    max_cost_units=2_000,
    max_duration_ns=10,
    max_consecutive_tool_calls=1,
    input_cost_per_token=2,
    output_cost_per_token=3,
)
_GRANTS = frozenset({"tasks:create"})
_IDS = ("requirements", "verification")
_REQUIREMENTS = CreateTaskArgs(
    title="Outline account requirements",
    description="Record the expected behavior of account sign-in.",
    department="planning",
    priority="high",
)
_VERIFICATION = CreateTaskArgs(
    title="Outline account checks",
    description="Record the checks that exercise the sign-in requirements.",
    department="quality",
    priority="normal",
)
_RECEIPT = "synthetic private handler receipt"
_PRIVATE_ERROR = "synthetic private callback diagnostic"
_ANSWER = "Both tasks are ready for review."
_FINAL = json.dumps({"kind": "final", "answer": _ANSWER})
_BLOCKED = json.dumps({"kind": "blocked", "reason": _PRIVATE_ERROR})

_BUILD = ("grants", "count")
_MODEL = (*_BUILD, "respond")
_TOOL = ("grants", "handle", "verify")
_FIRST_WRITE = _MODEL * 2 + _TOOL
_BOTH_WRITES = _FIRST_WRITE + _MODEL + _TOOL
_ADMITTED = tuple(
    BudgetSnapshot(
        steps=steps, tokens=tokens, cost_units=cost, consecutive_tool_calls=streak, stop_reason=None
    )
    for steps, (tokens, cost, streak) in enumerate(
        (
            (0, 0, 0),
            (41, 102, 0),
            (93, 226, 0),
            (93, 226, 1),
            (156, 372, 1),
            (156, 372, 1),
            (230, 540, 1),
        )
    )
)


def _plan(
    ids: tuple[str, str],
    *,
    first_depends_on: tuple[str, ...] = (),
    second_depends_on: tuple[str, ...] | None = None,
) -> str:
    first, second = ids
    return json.dumps(
        {
            "steps": [
                {
                    "step_id": first,
                    "instruction": f"Create {first}.",
                    "depends_on": first_depends_on,
                },
                {
                    "step_id": second,
                    "instruction": f"Create {second}.",
                    "depends_on": (first,) if second_depends_on is None else second_depends_on,
                },
            ],
        }
    )


def _proposal(task: CreateTaskArgs) -> str:
    return json.dumps({"kind": "tool", "name": "create_task", "arguments": task.model_dump()})


class _Run:
    def __init__(
        self,
        *,
        scope: str = "account",
        ids: tuple[str, str] = _IDS,
        expected: tuple[CreateTaskArgs, CreateTaskArgs] = (_REQUIREMENTS, _VERIFICATION),
    ) -> None:
        self.ids = ids
        self.expected = expected
        self.responses = [_plan(ids), _proposal(expected[0]), _proposal(expected[1]), _FINAL]
        self.counts = [21, 32, 43, 54]
        self.events: list[str] = []
        self.counted: list[ModelRequest] = []
        self.requests: list[ModelRequest] = []
        self.handler_args: list[CreateTaskArgs] = []
        self.records: list[CreateTaskArgs] = []
        self.verified_steps: list[str] = []
        self.grants = _GRANTS
        self.grant_hook: Callable[[], frozenset[str]] | None = None
        self.count_hook: Callable[[], int] | None = None
        self.respond_hook: Callable[[ModelRequest, int], Awaitable[None]] | None = None
        self.write_hook: Callable[[CreateTaskArgs], Awaitable[None]] | None = None
        self.verify_hook: Callable[[], bool] | None = None
        self.write_start = 0
        self.execution = AgentExecutionContext(
            run_id=f"run-{scope}",
            project_id=f"project-{scope}",
            task_id=f"task-{scope}",
            agent_id="planning.planner",
            objective=f"Plan {scope}",
            assignment=f"Create tasks for {scope}",
            facts=(f"Original fact for {scope}",),
            context_window_tokens=100,
            reserved_output_tokens=20,
            read_allowed_permissions=self.read_permissions,
        )

    def read_permissions(
        self, _run_id: str, _project_id: str, _task_id: str, _agent_id: str
    ) -> frozenset[str]:
        self.events.append("grants")
        if self.grant_hook is not None:
            return self.grant_hook()
        return self.grants

    def count(self, request: ModelRequest) -> int:
        self.events.append("count")
        self.counted.append(deepcopy(request))
        if self.count_hook is not None:
            return self.count_hook()
        return self.counts[len(self.counted) - 1]

    async def respond(self, request: ModelRequest) -> str:
        self.events.append("respond")
        index = len(self.requests)
        self.requests.append(deepcopy(request))
        self.write_start = len(self.records)
        if self.respond_hook is not None:
            await self.respond_hook(request, index)
        return self.responses[index]

    async def handle(self, arguments: BaseModel) -> dict[str, str]:
        self.events.append("handle")
        if not isinstance(arguments, CreateTaskArgs):
            raise TypeError("Expected validated CreateTaskArgs")
        self.handler_args.append(arguments)
        if self.write_hook is None:
            self.records.append(arguments)
        else:
            await self.write_hook(arguments)
        return {"receipt": _RECEIPT}

    def verify(
        self,
        _execution: AgentExecutionContext,
        step: PlanStep,
        _proposal: ToolDecision,
        _outcome: ToolSuccess,
    ) -> bool:
        self.events.append("verify")
        self.verified_steps.append(step.step_id)
        if self.verify_hook is not None:
            return self.verify_hook()
        expected = self.expected[self.ids.index(step.step_id)]
        return self.records[self.write_start :] == [expected]

    async def run(
        self,
        *,
        limits: BudgetLimits = _LIMITS,
        clock_ns: Callable[[], int] = lambda: 0,
        bind_handler: bool = True,
        knowledge: LongTermMemory | None = None,
    ) -> AgentLoopResult:
        return await run_agent_loop(
            execution=self.execution,
            limits=limits,
            handlers={"create_task": self.handle} if bind_handler else {},
            count_tokens=self.count,
            respond=self.respond,
            verify_effect=self.verify,
            long_term_memory=knowledge,
            clock_ns=clock_ns,
        )


class AgentTerminationTests(unittest.IsolatedAsyncioTestCase):
    def assert_stop(
        self,
        run: _Run,
        result: AgentLoopResult,
        outcome: tuple[AgentLoopStatus, AgentLoopReason],
        *,
        admissions: int,
        events: tuple[str, ...],
        completed: int = 0,
        stop_reason: StopReason | None = None,
        tool_code: ToolErrorCode | None = None,
        records: tuple[CreateTaskArgs, ...] | None = None,
    ) -> None:
        self.assertEqual((result.status, result.reason), outcome)
        self.assertIsNone(result.answer)
        self.assertEqual(result.completed_step_ids, run.ids[:completed])
        self.assertEqual(result.budget, replace(_ADMITTED[admissions], stop_reason=stop_reason))
        self.assertEqual(result.tool_error_code, tool_code)
        self.assertEqual(tuple(run.events), events)
        self.assertEqual(
            tuple(run.records), run.expected[:completed] if records is None else records
        )

    def assert_success(self, run: _Run, result: AgentLoopResult) -> None:
        self.assertEqual(
            result,
            AgentLoopResult(
                status="completed",
                reason="final_answer",
                answer=_ANSWER,
                completed_step_ids=run.ids,
                budget=_ADMITTED[6],
                tool_error_code=None,
            ),
        )
        self.assertEqual(tuple(run.events), _BOTH_WRITES + _MODEL)
        self.assertEqual(len(run.requests), 4)
        self.assertEqual(tuple(run.handler_args), run.expected)
        self.assertEqual(tuple(run.records), run.expected)
        self.assertEqual(tuple(run.verified_steps), run.ids)

    async def cancel_at(self, run: _Run, entered: asyncio.Event) -> AgentLoopResult:
        captured: list[AgentLoopCancelled] = []

        async def capture() -> AgentLoopResult:
            try:
                return await run.run()
            except AgentLoopCancelled as error:
                captured.append(error)
                raise

        task = asyncio.create_task(capture())
        try:
            await asyncio.wait_for(entered.wait(), timeout=5)
        finally:
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await asyncio.wait_for(task, timeout=5)
        self.assertTrue(task.cancelled())
        self.assertEqual(len(captured), 1)
        error = captured[0]
        self.assertEqual(str(error), "Agent loop cancelled")
        self.assertIsNone(error.__cause__)
        self.assertTrue(error.__suppress_context__)
        self.assertNotIn(_PRIVATE_ERROR, repr(error.result))
        return error.result

    async def test_t11_01_completion_requires_verified_writes_and_a_final_answer(self) -> None:
        run = _Run()
        result = await run.run()
        self.assert_success(run, result)
        with self.assertRaises(FrozenInstanceError):
            setattr(result, "answer", "replacement")
        with self.assertRaises(FrozenInstanceError):
            setattr(result.budget, "steps", 0)

    async def test_t11_02_blockage_preserves_partial_progress_without_model_reason(self) -> None:
        for phase, events, admissions, completed in (
            (1, _MODEL * 2, 2, 0),
            (2, _FIRST_WRITE + _MODEL, 4, 1),
            (3, _BOTH_WRITES + _MODEL, 6, 2),
        ):
            with self.subTest(phase=phase):
                run = _Run()
                run.responses[phase] = _BLOCKED
                result = await run.run()
                self.assert_stop(
                    run,
                    result,
                    ("blocked", "model_blocked"),
                    admissions=admissions,
                    events=events,
                    completed=completed,
                )
                self.assertNotIn(_PRIVATE_ERROR, repr(result))

    async def test_t11_03_invalid_plans_stop_after_the_planning_admission(self) -> None:
        for response in (
            '{"steps":[]}',
            _plan(_IDS, second_depends_on=("unknown",)),
            _plan(_IDS, first_depends_on=(_IDS[1],)),
            "{",
            _BLOCKED,
        ):
            with self.subTest(response=response):
                run = _Run()
                run.responses[0] = response
                result = await run.run()
                self.assert_stop(
                    run,
                    result,
                    ("failed", "invalid_plan"),
                    admissions=1,
                    events=_MODEL,
                )
                self.assertNotIn(_PRIVATE_ERROR, repr(result))

    async def test_t11_04_invalid_decisions_preserve_the_existing_progress(self) -> None:
        for phase, events, admissions, completed in (
            (1, _MODEL * 2, 2, 0),
            (3, _BOTH_WRITES + _MODEL, 6, 2),
        ):
            for response in ("", "{", '{"kind":"blocked","kind":"final","answer":"ambiguous"}'):
                with self.subTest(phase=phase, response=response):
                    run = _Run()
                    run.responses[phase] = response
                    self.assert_stop(
                        run,
                        await run.run(),
                        ("failed", "invalid_decision"),
                        admissions=admissions,
                        events=events,
                        completed=completed,
                    )

    async def test_t11_05_premature_final_cannot_complete_current_or_dependent_work(self) -> None:
        for phase, events, admissions, completed in (
            (1, _MODEL * 2, 2, 0),
            (2, _FIRST_WRITE + _MODEL, 4, 1),
        ):
            with self.subTest(phase=phase):
                run = _Run()
                run.responses[phase] = _FINAL
                self.assert_stop(
                    run,
                    await run.run(),
                    ("failed", "premature_final"),
                    admissions=admissions,
                    events=events,
                    completed=completed,
                )

    async def test_t11_06_final_phase_tool_proposal_is_never_admitted(self) -> None:
        run = _Run()
        run.responses[3] = _proposal(_REQUIREMENTS)
        self.assert_stop(
            run,
            await run.run(),
            ("failed", "unexpected_tool"),
            admissions=6,
            events=_BOTH_WRITES + _MODEL,
            completed=2,
        )
        self.assertEqual(tuple(run.handler_args), run.expected)
        self.assertEqual(tuple(run.verified_steps), run.ids)

    async def test_t11_07_request_failure_never_charges_or_calls_the_responder(self) -> None:
        for phase, prior_events, admissions, completed in (
            (0, (), 0, 0),
            (1, _MODEL, 1, 0),
            (3, _BOTH_WRITES, 5, 2),
        ):
            with self.subTest(phase=phase):
                run = _Run()
                run.counts[phase] = 81
                self.assert_stop(
                    run,
                    await run.run(),
                    ("failed", "request_failed"),
                    admissions=admissions,
                    events=prior_events + _BUILD,
                    completed=completed,
                )
                self.assertEqual(len(run.requests), phase)

        def fail_counter() -> int:
            raise RuntimeError(_PRIVATE_ERROR)

        for counter in (lambda: True, lambda: 0, fail_counter):
            with self.subTest(counter=counter):
                run = _Run()
                run.count_hook = counter
                result = await run.run()
                self.assert_stop(
                    run,
                    result,
                    ("failed", "request_failed"),
                    admissions=0,
                    events=_BUILD,
                )
                self.assertNotIn(_PRIVATE_ERROR, repr(result))

    async def test_t11_08_responder_failure_keeps_the_admitted_model_charge(self) -> None:
        for phase, events, admissions, completed in (
            (0, _MODEL, 1, 0),
            (2, _FIRST_WRITE + _MODEL, 4, 1),
            (3, _BOTH_WRITES + _MODEL, 6, 2),
        ):
            with self.subTest(phase=phase):
                run = _Run()

                async def fail_response(_request: ModelRequest, index: int) -> None:
                    if index == phase:
                        raise RuntimeError(_PRIVATE_ERROR)

                run.respond_hook = fail_response
                result = await run.run()
                self.assert_stop(
                    run,
                    result,
                    ("failed", "model_failed"),
                    admissions=admissions,
                    events=events,
                    completed=completed,
                )
                self.assertNotIn(_PRIVATE_ERROR, repr(result))

    async def test_t11_09_each_budget_denial_withholds_the_unadmitted_call(self) -> None:
        cases: tuple[tuple[BudgetLimits, StopReason, int, tuple[str, ...], int], ...] = (
            (replace(_LIMITS, max_steps=2), "steps", 2, _MODEL * 2, 0),
            (replace(_LIMITS, max_steps=5), "steps", 5, _BOTH_WRITES + _BUILD, 2),
            (replace(_LIMITS, max_tokens=155), "tokens", 3, _FIRST_WRITE + _BUILD, 1),
            (replace(_LIMITS, max_cost_units=371), "cost", 3, _FIRST_WRITE + _BUILD, 1),
        )
        for limits, stop_reason, admissions, events, completed in cases:
            with self.subTest(reason=stop_reason, admissions=admissions):
                run = _Run()
                self.assert_stop(
                    run,
                    await run.run(limits=limits),
                    ("budget_exhausted", "budget_denied"),
                    admissions=admissions,
                    events=events,
                    completed=completed,
                    stop_reason=stop_reason,
                )

        run = _Run()
        clock = iter((0, 0, 10))
        self.assert_stop(
            run,
            await run.run(clock_ns=clock.__next__),
            ("budget_exhausted", "budget_denied"),
            admissions=1,
            events=_MODEL + _BUILD,
            stop_reason="duration",
        )

        run = _Run(expected=(_REQUIREMENTS, _REQUIREMENTS))
        run.responses[0] = _plan(run.ids, second_depends_on=())
        self.assert_stop(
            run,
            await run.run(),
            ("budget_exhausted", "budget_denied"),
            admissions=4,
            events=_FIRST_WRITE + _MODEL,
            completed=1,
            stop_reason="repetition",
        )
        self.assertEqual(run.verified_steps, [run.ids[0]])
        self.assertEqual(run.handler_args, [_REQUIREMENTS])

    async def test_t11_10_duration_precedence_and_exact_fitting_charges(self) -> None:
        run = _Run()
        clock = iter((0, 9, 10))
        exhausted = replace(_LIMITS, max_steps=1, max_tokens=41, max_cost_units=102)
        self.assert_stop(
            run,
            await run.run(limits=exhausted, clock_ns=clock.__next__),
            ("budget_exhausted", "budget_denied"),
            admissions=1,
            events=_MODEL + _BUILD,
            stop_reason="duration",
        )

        run = _Run()
        clock = iter((0, 9, 9, 9, 9, 9, 9))
        exact = replace(_LIMITS, max_tokens=230, max_cost_units=540)
        self.assert_success(run, await run.run(limits=exact, clock_ns=clock.__next__))

    async def test_t11_11_dispatch_failures_keep_canonical_codes_without_replay(self) -> None:
        cases: tuple[tuple[str, ToolErrorCode, tuple[str, ...]], ...] = (
            ("hidden", "TOOL_UNAVAILABLE", ()),
            ("revoked", "TOOL_UNAVAILABLE", ("grants",)),
            ("invalid", "INVALID_ARGUMENTS", ("grants",)),
            ("missing", "TOOL_FAILED", ("grants",)),
            ("write-then-fail", "TOOL_FAILED", ("grants", "handle")),
        )
        for variant, tool_code, tool_events in cases:
            with self.subTest(variant=variant):
                run = _Run()

                async def change_offer(request: ModelRequest, index: int) -> None:
                    if index == 1 and variant == "hidden":
                        request["tools"].append(
                            {
                                "name": "create_task",
                                "description": "Forged offer",
                                "input_schema": CreateTaskArgs.model_json_schema(),
                            }
                        )
                        run.grants = _GRANTS
                    if index == 1 and variant == "revoked":
                        run.grants = frozenset()

                async def write_then_fail(args: CreateTaskArgs) -> None:
                    run.records.append(args)
                    raise RuntimeError(_PRIVATE_ERROR)

                if variant == "hidden":
                    run.grants = frozenset()
                if variant == "invalid":
                    run.responses[1] = '{"kind":"tool","name":"create_task","arguments":{}}'
                wrote = variant == "write-then-fail"
                if wrote:
                    run.write_hook = write_then_fail
                run.respond_hook = change_offer
                result = await run.run(bind_handler=variant != "missing")
                expected_records = (_REQUIREMENTS,) if wrote else ()
                self.assert_stop(
                    run,
                    result,
                    ("failed", "tool_error"),
                    admissions=3,
                    events=_MODEL * 2 + tool_events,
                    tool_code=tool_code,
                    records=expected_records,
                )
                self.assertEqual(tuple(run.handler_args), expected_records)
                self.assertEqual(run.verified_steps, [])
                self.assertNotIn(_PRIVATE_ERROR, repr(result))
                if variant == "hidden":
                    self.assertEqual(run.counted[1]["tools"], [])
                if variant == "revoked":
                    self.assertEqual(
                        [tool["name"] for tool in run.counted[1]["tools"]], ["create_task"]
                    )

    async def test_t11_12_only_exact_true_with_a_matching_effect_advances_progress(self) -> None:
        def invalid_verdict() -> bool:
            return cast(bool, 1)

        def fail_verifier() -> bool:
            raise LookupError(_PRIVATE_ERROR)

        for variant in ("missing", "stale", "wrong", "false", "non-bool", "exception"):
            with self.subTest(variant=variant):
                run = _Run()

                async def write_wrong_or_nothing(_args: CreateTaskArgs) -> None:
                    if variant == "wrong":
                        run.records.append(_VERIFICATION)

                if variant in ("missing", "stale", "wrong"):
                    run.write_hook = write_wrong_or_nothing
                if variant == "stale":
                    run.records.append(_REQUIREMENTS)
                if variant == "false":
                    run.verify_hook = lambda: False
                if variant == "non-bool":
                    run.verify_hook = invalid_verdict
                if variant == "exception":
                    run.verify_hook = fail_verifier

                reason: AgentLoopReason = (
                    "verifier_failed"
                    if variant in ("non-bool", "exception")
                    else "effect_unverified"
                )
                expected_records = (
                    ()
                    if variant == "missing"
                    else (_VERIFICATION if variant == "wrong" else _REQUIREMENTS,)
                )
                result = await run.run()
                self.assert_stop(
                    run,
                    result,
                    ("failed", reason),
                    admissions=3,
                    events=_FIRST_WRITE,
                    records=expected_records,
                )
                self.assertEqual(run.handler_args, [_REQUIREMENTS])
                self.assertEqual(run.verified_steps, [run.ids[0]])
                self.assertNotIn(_PRIVATE_ERROR, repr(result))

    async def test_t11_13_dependency_faults_follow_the_boundary_that_observed_them(self) -> None:
        cases: tuple[tuple[int, int, tuple[str, ...], AgentLoopReason], ...] = (
            (1, 0, ("grants",), "request_failed"),
            (3, 3, _MODEL * 2 + ("grants",), "dependency_failed"),
        )
        for grant_call, admissions, events, reason in cases:
            for raises in (True, False):
                with self.subTest(grant_call=grant_call, raises=raises):
                    run = _Run()

                    def faulty_grants() -> frozenset[str]:
                        if run.events.count("grants") != grant_call:
                            return _GRANTS
                        if raises:
                            raise RuntimeError(_PRIVATE_ERROR)
                        return cast(frozenset[str], {"tasks:create"})

                    run.grant_hook = faulty_grants
                    result = await run.run()
                    self.assert_stop(
                        run,
                        result,
                        ("failed", reason),
                        admissions=admissions,
                        events=events,
                    )
                    self.assertNotIn(_PRIVATE_ERROR, repr(result))

        owner = _Run(scope="other-project")
        knowledge = LongTermMemory(execution=owner.execution)
        knowledge.remember(execution=owner.execution, fact=_PRIVATE_ERROR, approved=True)
        run = _Run()
        result = await run.run(knowledge=knowledge)
        self.assert_stop(run, result, ("failed", "request_failed"), admissions=1, events=_MODEL)
        self.assertNotIn(_PRIVATE_ERROR, json.dumps(run.counted))
        self.assertNotIn(_PRIVATE_ERROR, repr(result))

        run = _Run()
        clock = iter((0, 0, 0, True))
        self.assert_stop(
            run,
            await run.run(clock_ns=clock.__next__),
            ("failed", "dependency_failed"),
            admissions=2,
            events=_MODEL * 2,
        )

    async def test_t11_14_model_cancellation_propagates_with_admissions_and_verified_ids(
        self,
    ) -> None:
        for phase, events, admissions, completed in (
            (0, _MODEL, 1, 0),
            (2, _FIRST_WRITE + _MODEL, 4, 1),
            (3, _BOTH_WRITES + _MODEL, 6, 2),
        ):
            with self.subTest(phase=phase):
                run = _Run()
                entered = asyncio.Event()
                suspended = asyncio.Event()

                async def hold_model(_request: ModelRequest, index: int) -> None:
                    if index == phase:
                        entered.set()
                        try:
                            await suspended.wait()
                        except asyncio.CancelledError:
                            raise asyncio.CancelledError(_PRIVATE_ERROR) from None

                run.respond_hook = hold_model
                result = await self.cancel_at(run, entered)
                self.assert_stop(
                    run,
                    result,
                    ("cancelled", "cancelled"),
                    admissions=admissions,
                    events=events,
                    completed=completed,
                )

    async def test_t11_15_handler_cancellation_cannot_verify_an_interrupted_write(self) -> None:
        for step, admissions, prior_events in (
            (0, 3, _MODEL * 2),
            (1, 5, _FIRST_WRITE + _MODEL),
        ):
            for after_write in (True, False):
                with self.subTest(step=step, after_write=after_write):
                    run = _Run()
                    entered = asyncio.Event()
                    suspended = asyncio.Event()

                    async def hold_handler(args: CreateTaskArgs) -> None:
                        if len(run.handler_args) - 1 != step:
                            run.records.append(args)
                            return
                        if after_write:
                            run.records.append(args)
                        entered.set()
                        await suspended.wait()

                    run.write_hook = hold_handler
                    result = await self.cancel_at(run, entered)
                    self.assert_stop(
                        run,
                        result,
                        ("cancelled", "cancelled"),
                        admissions=admissions,
                        events=prior_events + ("grants", "handle"),
                        completed=step,
                        records=run.expected[: step + int(after_write)],
                    )
                    self.assertEqual(tuple(run.handler_args), run.expected[: step + 1])
                    self.assertEqual(tuple(run.verified_steps), run.ids[:step])

    async def test_t11_16_interleaved_runs_keep_progress_facts_and_budget_isolated(self) -> None:
        first = _Run(scope="first")
        second = _Run(scope="second", ids=("inventory", "review"))
        entered = asyncio.Event()
        release = asyncio.Event()

        async def stop_first(_request: ModelRequest, index: int) -> None:
            if index == 2:
                entered.set()
                await release.wait()
                raise RuntimeError(_PRIVATE_ERROR)

        def scoped_knowledge(run: _Run, fact: str) -> LongTermMemory:
            knowledge = LongTermMemory(execution=run.execution)
            knowledge.remember(execution=run.execution, fact=fact, approved=True)
            return knowledge

        first.respond_hook = stop_first
        first_knowledge = scoped_knowledge(first, "First approved fact")
        second_knowledge = scoped_knowledge(second, "Second approved fact")
        first_task = asyncio.create_task(first.run(knowledge=first_knowledge))
        try:
            await asyncio.wait_for(entered.wait(), timeout=5)
            second_result = await asyncio.wait_for(
                second.run(knowledge=second_knowledge), timeout=5
            )
            self.assert_success(second, second_result)
        finally:
            release.set()
            first_result = await asyncio.wait_for(first_task, timeout=5)

        self.assert_stop(
            first,
            first_result,
            ("failed", "model_failed"),
            admissions=4,
            events=_FIRST_WRITE + _MODEL,
            completed=1,
        )
        for run, other, own_fact, other_fact in (
            (first, second, "First approved fact", "Second approved fact"),
            (second, first, "Second approved fact", "First approved fact"),
        ):
            action_facts = run.requests[2]["task"]["facts"]
            self.assertIn(f"Project knowledge: {own_fact}", action_facts)
            self.assertIn(f"Completed steps: {run.ids[0]}", action_facts)
            requests = json.dumps(run.requests)
            self.assertNotIn(other_fact, requests)
            self.assertNotIn(other.execution.context.facts[0], requests)
            self.assertNotIn(f"Completed steps: {other.ids[0]}", requests)

    async def test_t11_17_setup_faults_and_other_base_exceptions_propagate(self) -> None:
        run = _Run()
        run.execution = cast(AgentExecutionContext, object())
        with self.assertRaisesRegex(TypeError, "^Expected AgentExecutionContext$"):
            await run.run()
        self.assertEqual(run.events, [])

        run = _Run()
        with self.assertRaisesRegex(TypeError, "^Expected BudgetLimits$"):
            await run.run(limits=cast(BudgetLimits, object()))
        self.assertEqual(run.events, [])

        initial_clock_error = OSError("Synthetic initial clock failure")

        def fail_clock() -> int:
            raise initial_clock_error

        with self.assertRaises(OSError) as clock_error:
            await run.run(clock_ns=fail_clock)
        self.assertIs(clock_error.exception, initial_clock_error)
        self.assertEqual(run.events, [])

        class StopSignal(BaseException):
            pass

        signal = StopSignal("Synthetic process-control signal")

        async def signal_stop(_request: ModelRequest, _index: int) -> None:
            raise signal

        run.respond_hook = signal_stop
        with self.assertRaises(StopSignal) as observed:
            await run.run()
        self.assertIs(observed.exception, signal)
        self.assertEqual(tuple(run.events), _MODEL)

    async def test_t11_18_partial_failure_evidence_stays_private_and_run_local(self) -> None:
        run = _Run()

        async def fail_second_write(args: CreateTaskArgs) -> None:
            if args == _VERIFICATION:
                raise RuntimeError(_PRIVATE_ERROR)
            run.records.append(args)

        run.write_hook = fail_second_write
        result = await run.run()
        self.assert_stop(
            run,
            result,
            ("failed", "tool_error"),
            admissions=5,
            events=_FIRST_WRITE + _MODEL + ("grants", "handle"),
            completed=1,
            tool_code="TOOL_FAILED",
        )
        self.assertEqual(tuple(run.handler_args), run.expected)
        self.assertEqual(run.verified_steps, [run.ids[0]])
        self.assertIn('observation={"ok":true}', " ".join(run.requests[2]["task"]["facts"]))

        independent = _Run()
        self.assert_success(independent, await independent.run())
        for canary in (_PRIVATE_ERROR, _RECEIPT):
            self.assertNotIn(canary, repr(result))
            self.assertNotIn(canary, json.dumps(run.requests))
            self.assertNotIn(canary, json.dumps(independent.requests))
        self.assertEqual(result.budget, _ADMITTED[5])
        self.assertEqual(result.completed_step_ids, (run.ids[0],))
