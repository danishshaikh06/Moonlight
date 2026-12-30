import json
import unittest
from asyncio import CancelledError
from collections.abc import Callable
from dataclasses import FrozenInstanceError, replace
from typing import cast

from pydantic import BaseModel

from moonlight.protocol.agent_decision import ToolDecision, parse_agent_decision
from moonlight.protocol.execution_plan import parse_execution_plan
from moonlight.protocol.model_request import ModelRequest
from moonlight.runtime.execution_budget import (
    BudgetLimits,
    BudgetSnapshot,
    ExecutionBudget,
    StopReason,
)
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.long_term_memory import LongTermMemory
from moonlight.runtime.short_term_memory import ShortTermMemory
from moonlight.tools.schemas import CreateTaskArgs
from moonlight.tools.tool_dispatcher import ToolCallResult, dispatch_tool_result, tool_failure

_LIMITS = BudgetLimits(
    max_steps=100,
    max_tokens=10_000,
    max_cost_units=100_000,
    max_duration_ns=100,
    max_consecutive_tool_calls=2,
    input_cost_per_token=2,
    output_cost_per_token=5,
)
_CREATE = frozenset({"tasks:create"})
_CREATE_ARGS = {
    "title": "Design sign-in flow",
    "description": "Document and review the proposed sign-in flow.",
    "department": "engineering",
    "priority": "normal",
}
_CREATE_RESPONSE = json.dumps({"kind": "tool", "name": "create_task", "arguments": _CREATE_ARGS})
_A = '{"kind":"tool","name":"a","arguments":{"nested":{"text":"café","number":1}}}'
_B = '{"kind":"tool","name":"b","arguments":{}}'
_EMPTY = BudgetSnapshot(steps=0, tokens=0, cost_units=0, consecutive_tool_calls=0, stop_reason=None)


class _IntSubclass(int):
    pass


class _ExecutionSubclass(AgentExecutionContext):
    pass


class _LimitsSubclass(BudgetLimits):
    pass


class _ToolSubclass(ToolDecision):
    pass


class _Clock:
    def __init__(self, reading: object = 1_000) -> None:
        self.reading = reading
        self.samples = 0

    def __call__(self) -> int:
        self.samples += 1
        if isinstance(self.reading, BaseException):
            raise self.reading
        return cast(int, self.reading)


def _parse_tool(reply: str) -> ToolDecision:
    decision = parse_agent_decision(reply)
    if not isinstance(decision, ToolDecision):
        raise AssertionError("Expected a tool proposal")
    return decision


class _Run:
    """Offline caller that uses the real request builder, parser, and dispatcher."""

    def __init__(self, *, run_id: str = "r1", limits: BudgetLimits = _LIMITS) -> None:
        self.events: list[str] = []
        self.grants = _CREATE
        self.count_result: int | BaseException = 30
        self.counted: list[ModelRequest] = []
        self.responses: list[ModelRequest] = []
        self.advertised_names: frozenset[str] = frozenset()
        self.response = _CREATE_RESPONSE
        self.response_error: BaseException | None = None
        self.handler_error: Exception | None = None
        self.handler_calls: list[BaseModel] = []
        self.clock = _Clock()
        self.execution = self.make_execution(run_id)
        self.budget = ExecutionBudget(execution=self.execution, limits=limits, clock_ns=self.clock)
        plan = parse_execution_plan(
            '{"steps":[{"step_id":"design","instruction":"Design sign-in.","depends_on":[]}]}'
        )
        self.memory = ShortTermMemory(execution=self.execution, plan=plan)

    def make_execution(
        self, run_id: str, execution_type: type[AgentExecutionContext] = AgentExecutionContext
    ) -> AgentExecutionContext:
        return execution_type(
            run_id=run_id,
            project_id="p1",
            task_id="t1",
            objective="Plan authentication",
            assignment="Design sign-in",
            agent_id="planning.planner",
            facts=("Keep sign-in accessible.",),
            context_window_tokens=100,
            reserved_output_tokens=20,
            read_allowed_permissions=self._read_grants,
        )

    def _read_grants(
        self, _run_id: str, _project_id: str, _task_id: str, _agent_id: str
    ) -> frozenset[str]:
        self.events.append("read")
        return self.grants

    def _count(self, request: ModelRequest) -> int:
        self.events.append("count")
        self.counted.append(request)
        if isinstance(self.count_result, BaseException):
            raise self.count_result
        return self.count_result

    async def _respond(self, request: ModelRequest) -> str:
        self.events.append("respond")
        self.responses.append(request)
        if self.response_error is not None:
            raise self.response_error
        return self.response

    async def _handle(self, arguments: BaseModel) -> dict[str, object]:
        self.events.append("handle")
        self.handler_calls.append(arguments)
        if self.handler_error is not None:
            raise self.handler_error
        return {"private": "handler output"}

    async def model(self, *, knowledge: LongTermMemory | None = None) -> str:
        input_tokens = 0

        def capture_count(request: ModelRequest) -> int:
            nonlocal input_tokens
            input_tokens = self._count(request)
            return input_tokens

        request = self.memory.build_request(count_tokens=capture_count, long_term_memory=knowledge)
        self.advertised_names = frozenset(tool["name"] for tool in request["tools"])
        reason = self.budget.admit_model(input_tokens=input_tokens)
        if reason is not None:
            return reason
        return await self._respond(request)

    async def tool(self, decision: ToolDecision) -> ToolCallResult | StopReason:
        if decision.name not in self.advertised_names:
            raise AssertionError("Fixture requires an originally advertised tool")
        reason = self.budget.admit_tool(decision=decision)
        if reason is not None:
            return reason
        grants = self.execution.get_grants()
        self.events.append("dispatch")
        return await dispatch_tool_result(
            decision.name,
            decision.arguments,
            handlers={"create_task": self._handle},
            granted_permissions=grants,
        )


class ExecutionBudgetTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.run_fixture = _Run()
        self.a = _parse_tool(_A)
        self.b = _parse_tool(_B)

    def _budget(self, limits: BudgetLimits, clock: _Clock | None = None) -> ExecutionBudget:
        return ExecutionBudget(
            execution=self.run_fixture.execution, limits=limits, clock_ns=clock or _Clock()
        )

    def _assert_usage(
        self,
        budget: ExecutionBudget,
        steps: int,
        tokens: int,
        cost_units: int,
        streak: int = 0,
        reason: StopReason | None = None,
    ) -> None:
        self.assertEqual(
            budget.snapshot,
            BudgetSnapshot(
                steps=steps,
                tokens=tokens,
                cost_units=cost_units,
                consecutive_tool_calls=streak,
                stop_reason=reason,
            ),
        )

    def _assert_error(
        self,
        error_type: type[BaseException],
        message: str | None,
        target: Callable[..., object],
        /,
        *args: object,
        **kwargs: object,
    ) -> BaseException:
        with self.assertRaises(error_type) as caught:
            target(*args, **kwargs)
        self.assertIs(type(caught.exception), error_type)
        if message is not None:
            self.assertEqual(caught.exception.args, (message,))
        return caught.exception

    def test_b01_isolates_runs_and_freezes_snapshots_and_limits(self) -> None:
        first = self.run_fixture
        second = _Run(run_id="r2")
        initial = first.budget.snapshot
        self.assertEqual(initial, _EMPTY)
        self.assertIsNone(first.budget.admit_model(input_tokens=30))
        self.assertIsNone(first.budget.admit_tool(decision=self.a))
        self._assert_usage(first.budget, 2, 50, 160, 1)
        self.assertEqual(initial, _EMPTY)
        self.assertEqual(second.budget.snapshot, _EMPTY)
        for value, field in ((_LIMITS, "max_steps"), (first.budget.snapshot, "steps")):
            with self.subTest(field=field), self.assertRaises(FrozenInstanceError):
                setattr(value, field, 0)
        self.assertEqual(first.events, [])
        self.assertEqual(second.events, [])

    def test_b02_validates_each_limit_without_coercion_in_field_order(self) -> None:
        values = {
            "max_steps": 1,
            "max_tokens": 1,
            "max_cost_units": 1,
            "max_duration_ns": 1,
            "max_consecutive_tool_calls": 1,
            "input_cost_per_token": 0,
            "output_cost_per_token": 0,
        }
        minimum_limits = BudgetLimits(**values)
        self.assertEqual(minimum_limits.input_cost_per_token, 0)
        self.assertEqual(minimum_limits.output_cost_per_token, 0)
        for field, minimum in values.items():
            for invalid in (True, _IntSubclass(1), 1.0, None, -1, 0):
                with self.subTest(field=field, value=invalid, kind=type(invalid)):
                    if type(invalid) is not int:
                        self._assert_error(
                            TypeError,
                            "Invalid budget limit",
                            BudgetLimits,
                            **(values | {field: invalid}),
                        )
                    elif invalid < minimum:
                        self._assert_error(
                            ValueError,
                            "Invalid budget limit",
                            BudgetLimits,
                            **(values | {field: invalid}),
                        )
                    else:
                        self.assertEqual(getattr(BudgetLimits(**values), field), 0)
        missing = values.copy()
        del missing["max_steps"]
        self._assert_error(TypeError, None, BudgetLimits, **missing)
        self._assert_error(TypeError, None, BudgetLimits, **values, extra=0)
        self._assert_error(TypeError, None, BudgetLimits, *values.values())
        self._assert_error(
            ValueError,
            "Invalid budget limit",
            BudgetLimits,
            **(values | {"max_steps": 0, "max_tokens": True}),
        )
        self._assert_error(
            TypeError,
            "Invalid budget limit",
            BudgetLimits,
            **(values | {"max_steps": True, "max_tokens": 0}),
        )

    def test_b03_validates_bindings_before_initial_clock_sample(self) -> None:
        run = self.run_fixture
        clock = _Clock()
        execution_subclass = run.make_execution("subclass", _ExecutionSubclass)
        limits_subclass = _LimitsSubclass(
            max_steps=1,
            max_tokens=1,
            max_cost_units=1,
            max_duration_ns=1,
            max_consecutive_tool_calls=1,
            input_cost_per_token=0,
            output_cost_per_token=0,
        )
        self._assert_error(TypeError, None, ExecutionBudget, run.execution, _LIMITS, clock)
        for execution in (None, execution_subclass):
            self._assert_error(
                TypeError,
                "Expected AgentExecutionContext",
                ExecutionBudget,
                execution=execution,
                limits=_LIMITS,
                clock_ns=clock,
            )
        for limits in (None, limits_subclass):
            self._assert_error(
                TypeError,
                "Expected BudgetLimits",
                ExecutionBudget,
                execution=run.execution,
                limits=limits,
                clock_ns=clock,
            )
        self._assert_error(
            TypeError,
            "Expected AgentExecutionContext",
            ExecutionBudget,
            execution=None,
            limits=None,
            clock_ns=None,
        )
        self._assert_error(
            TypeError,
            "Expected BudgetLimits",
            ExecutionBudget,
            execution=run.execution,
            limits=None,
            clock_ns=None,
        )
        self._assert_error(
            TypeError,
            "Invalid budget clock",
            ExecutionBudget,
            execution=run.execution,
            limits=_LIMITS,
            clock_ns=None,
        )
        self.assertEqual(clock.samples, 0)
        budget = self._budget(_LIMITS, clock)
        self.assertEqual(budget.snapshot, _EMPTY)
        self.assertEqual(clock.samples, 1)
        self.assertEqual(run.events, [])

    def test_b04_validates_input_count_then_reserves_full_output(self) -> None:
        run = self.run_fixture
        for invalid in (True, _IntSubclass(1), None, 1.0, 0, -1):
            with self.subTest(value=invalid, kind=type(invalid)):
                error_type = ValueError if type(invalid) is int else TypeError
                self._assert_error(
                    error_type, "Invalid input tokens", run.budget.admit_model, input_tokens=invalid
                )
                self.assertEqual(run.budget.snapshot, _EMPTY)
                self.assertEqual(run.clock.samples, 1)
        for _ in range(2):
            self.assertIsNone(run.budget.admit_model(input_tokens=30))
        self._assert_usage(run.budget, 2, 100, 320)
        self.assertEqual(run.clock.samples, 3)

    def test_b05_counts_both_models_and_tools_as_steps(self) -> None:
        budget = self._budget(replace(_LIMITS, max_steps=2))
        self.assertIsNone(budget.admit_model(input_tokens=30))
        self.assertIsNone(budget.admit_tool(decision=self.a))
        self.assertEqual(budget.admit_model(input_tokens=30), "steps")
        self._assert_usage(budget, 2, 50, 160, 1, "steps")

        budget = self._budget(replace(_LIMITS, max_steps=1))
        self.assertIsNone(budget.admit_model(input_tokens=30))
        self.assertEqual(budget.admit_tool(decision=self.a), "steps")
        self._assert_usage(budget, 1, 50, 160, reason="steps")

    def test_b06_denies_token_overrun_and_stops_at_exact_cap(self) -> None:
        budget = self._budget(replace(_LIMITS, max_tokens=49))
        self.assertEqual(budget.admit_model(input_tokens=30), "tokens")
        self._assert_usage(budget, 0, 0, 0, reason="tokens")
        self.assertEqual(budget.admit_tool(decision=self.a), "tokens")

        for cap in (50, 99):
            with self.subTest(cap=cap):
                budget = self._budget(replace(_LIMITS, max_tokens=cap))
                self.assertIsNone(budget.admit_model(input_tokens=30))
                self._assert_usage(budget, 1, 50, 160)
                if cap == 50:
                    self.assertEqual(budget.admit_tool(decision=self.a), "tokens")
                else:
                    self.assertEqual(budget.admit_model(input_tokens=30), "tokens")
                self._assert_usage(budget, 1, 50, 160, reason="tokens")

    def test_b07_reserves_exact_integer_cost_including_zero_rates(self) -> None:
        budget = self._budget(replace(_LIMITS, max_cost_units=159))
        self.assertEqual(budget.admit_model(input_tokens=30), "cost")
        self._assert_usage(budget, 0, 0, 0, reason="cost")

        for cap in (160, 319):
            with self.subTest(cap=cap):
                budget = self._budget(replace(_LIMITS, max_cost_units=cap))
                self.assertIsNone(budget.admit_model(input_tokens=30))
                if cap == 160:
                    self.assertEqual(budget.admit_tool(decision=self.a), "cost")
                else:
                    self.assertEqual(budget.admit_model(input_tokens=30), "cost")
                self._assert_usage(budget, 1, 50, 160, reason="cost")

        budget = self._budget(replace(_LIMITS, input_cost_per_token=0, output_cost_per_token=0))
        self.assertIsNone(budget.admit_model(input_tokens=30))
        self.assertIsNone(budget.admit_tool(decision=self.a))
        self._assert_usage(budget, 2, 50, 0, 1)

        base = 2**53
        budget = self._budget(
            replace(
                _LIMITS,
                max_cost_units=100 * base,
                input_cost_per_token=base + 1,
                output_cost_per_token=base + 3,
            )
        )
        self.assertIsNone(budget.admit_model(input_tokens=30))
        self._assert_usage(budget, 1, 50, 50 * base + 90)

    def test_b08_uses_stop_priority_and_skips_all_work_once_latched(self) -> None:
        budget = self._budget(replace(_LIMITS, max_tokens=49, max_cost_units=159))
        self.assertEqual(budget.admit_model(input_tokens=30), "tokens")
        self._assert_usage(budget, 0, 0, 0, reason="tokens")

        cases: tuple[tuple[int, StopReason], ...] = ((99, "steps"), (100, "duration"))
        for elapsed, reason in cases:
            with self.subTest(elapsed=elapsed):
                clock = _Clock()
                budget = self._budget(
                    replace(_LIMITS, max_steps=1, max_tokens=50, max_cost_units=160), clock
                )
                self.assertIsNone(budget.admit_model(input_tokens=30))
                clock.reading = 1_000 + elapsed
                self.assertEqual(budget.admit_tool(decision=self.a), reason)
                self._assert_usage(budget, 1, 50, 160, reason=reason)
                clock.reading = AssertionError("Clock sampled after stop")
                self.assertEqual(budget.admit_model(input_tokens=cast(int, None)), reason)
                self.assertEqual(budget.admit_tool(decision=cast(ToolDecision, None)), reason)
                self.assertEqual(clock.samples, 3)
                self._assert_usage(budget, 1, 50, 160, reason=reason)

    def test_b09_checks_elapsed_nanoseconds_only_on_admission(self) -> None:
        clock = _Clock(-10)
        budget = self._budget(_LIMITS, clock)
        self.assertEqual(budget.snapshot, _EMPTY)
        self.assertEqual(clock.samples, 1)
        self.assertIsNone(budget.admit_model(input_tokens=30))
        clock.reading = 89
        self.assertIsNone(budget.admit_tool(decision=self.a))
        clock.reading = 90
        self._assert_usage(budget, 2, 50, 160, 1)
        self.assertEqual(clock.samples, 3)
        self.assertEqual(budget.admit_model(input_tokens=30), "duration")
        self._assert_usage(budget, 2, 50, 160, 1, "duration")

        clock = _Clock(-10)
        budget = self._budget(_LIMITS, clock)
        clock.reading = 91
        self.assertEqual(budget.admit_model(input_tokens=30), "duration")
        self._assert_usage(budget, 0, 0, 0, reason="duration")

    def test_b10_preserves_state_on_bad_clock_readings_and_exceptions(self) -> None:
        for invalid in (True, 1_000.0, _IntSubclass(1_000)):
            with self.subTest(start=invalid, kind=type(invalid)):
                clock = _Clock(invalid)
                self._assert_error(TypeError, "Invalid clock reading", self._budget, _LIMITS, clock)
                self.assertEqual(clock.samples, 1)

        for invalid in (
            True,
            1_050.0,
            _IntSubclass(1_050),
            1_010,
            RuntimeError(),
            CancelledError(),
        ):
            with self.subTest(reading=invalid, kind=type(invalid)):
                clock = _Clock()
                budget = self._budget(_LIMITS, clock)
                clock.reading = 1_020
                self.assertIsNone(budget.admit_tool(decision=self.a))
                clock.reading = invalid
                if isinstance(invalid, BaseException):
                    error = self._assert_error(
                        type(invalid), None, budget.admit_tool, decision=self.b
                    )
                    self.assertIs(error, invalid)
                else:
                    error_type = ValueError if type(invalid) is int else TypeError
                    self._assert_error(
                        error_type, "Invalid clock reading", budget.admit_tool, decision=self.b
                    )
                self.assertEqual(clock.samples, 3)
                self._assert_usage(budget, 1, 0, 0, 1)

    def test_b11_matches_canonical_tool_identity_across_model_calls(self) -> None:
        budget = self.run_fixture.budget
        equivalent = _parse_tool(
            r'{"kind":"tool","name":"a","arguments":{"nested":{"number":1,"text":"caf\u00e9"}}}'
        )
        self.assertIsNone(budget.admit_tool(decision=self.a))
        self._assert_usage(budget, 1, 0, 0, 1)
        self.assertIsNone(budget.admit_model(input_tokens=30))
        self._assert_usage(budget, 2, 50, 160, 1)
        self.assertIsNone(budget.admit_tool(decision=equivalent))
        self._assert_usage(budget, 3, 50, 160, 2)
        self.assertIsNone(budget.admit_model(input_tokens=30))
        self._assert_usage(budget, 4, 100, 320, 2)
        self.assertEqual(budget.admit_tool(decision=self.a), "repetition")
        self._assert_usage(budget, 4, 100, 320, 2, "repetition")

    def test_b12_resets_streak_on_a_distinct_tool_identity(self) -> None:
        args: dict[str, object] = {"value": "same", "items": [1, 2], "number": 1}
        baseline = _parse_tool(json.dumps({"kind": "tool", "name": "a", "arguments": args}))
        limits = replace(_LIMITS, max_consecutive_tool_calls=1)
        for name, arguments in (
            ("b", args),
            ("A", args),
            ("a", args | {"value": "Same"}),
            ("a", args | {"items": [2, 1]}),
            ("a", args | {"number": 1.0}),
        ):
            with self.subTest(name=name, arguments=arguments):
                budget = self._budget(limits)
                changed = _parse_tool(
                    json.dumps({"kind": "tool", "name": name, "arguments": arguments})
                )
                self.assertIsNone(budget.admit_tool(decision=baseline))
                self.assertIsNone(budget.admit_tool(decision=changed))
                self._assert_usage(budget, 2, 0, 0, 1)

        budget = self._budget(limits)
        for steps, decision in enumerate((self.a, self.b, self.a), start=1):
            self.assertIsNone(budget.admit_tool(decision=decision))
            self._assert_usage(budget, steps, 0, 0, 1)
        self.assertEqual(budget.admit_tool(decision=self.a), "repetition")
        self._assert_usage(budget, 3, 0, 0, 1, "repetition")

    def test_b13_rejects_invalid_tools_without_disclosing_identity(self) -> None:
        clock = _Clock()
        budget = self._budget(replace(_LIMITS, max_consecutive_tool_calls=1), clock)
        marker = "synthetic private argument"
        reply = json.dumps({"kind": "tool", "name": "a", "arguments": {"value": marker}})
        valid = _parse_tool(reply)
        self.assertIsNone(budget.admit_tool(decision=valid))
        before = budget.snapshot
        for invalid in (
            {"name": "a", "arguments": {}},
            parse_agent_decision('{"kind":"final","answer":"done"}'),
            parse_agent_decision('{"kind":"blocked","reason":"waiting"}'),
            _ToolSubclass(kind="tool", name="a", arguments={}),
        ):
            self._assert_error(
                TypeError, "Expected ToolDecision", budget.admit_tool, decision=invalid
            )
            self.assertEqual(budget.snapshot, before)
            self.assertEqual(clock.samples, 2)
        malformed = _parse_tool(reply)
        malformed.arguments["number"] = float("nan")
        error = self._assert_error(
            ValueError, "Invalid tool identity", budget.admit_tool, decision=malformed
        )
        self.assertTrue(error.__suppress_context__)
        self.assertEqual(budget.snapshot, before)
        self.assertEqual(clock.samples, 2)
        self.assertEqual(budget.admit_tool(decision=valid), "repetition")
        self._assert_usage(budget, 1, 0, 0, 1, "repetition")
        for diagnostic in (str(error), repr(budget), repr(before), repr(budget.snapshot)):
            self.assertNotIn(marker, diagnostic)
        self.assertEqual(valid.arguments, {"value": marker})

    async def test_b14_counts_exact_memory_request_before_admission(self) -> None:
        run = self.run_fixture
        knowledge = LongTermMemory(execution=run.execution)
        knowledge.remember(execution=run.execution, fact="Sign-in requires MFA.", approved=True)
        run.memory.record_tool(
            step_id="design", outcome={"ok": True, "result": {}}, completed=False
        )
        run.count_result = 80
        self.assertEqual(await run.model(knowledge=knowledge), _CREATE_RESPONSE)
        self.assertEqual(run.events, ["read", "count", "respond"])
        self.assertEqual(len(run.counted), 1)
        request = run.counted[0]
        self.assertIs(request, run.responses[0])
        self.assertEqual(request["system"], run.execution.context.system_prompt)
        self.assertEqual(request["role"], run.execution.context.role)
        self.assertEqual(
            request["task"],
            {
                "objective": "Plan authentication",
                "assignment": "Design sign-in",
                "facts": [
                    "Keep sign-in accessible.",
                    "Project knowledge: Sign-in requires MFA.",
                    'Step design | action=tool | observation={"ok":true} | completed=false',
                ],
            },
        )
        self.assertEqual([tool["name"] for tool in request["tools"]], ["create_task"])
        self.assertEqual(request["tools"][0]["input_schema"], CreateTaskArgs.model_json_schema())
        self._assert_usage(run.budget, 1, 100, 260)

        run.count_result = 81
        with self.assertRaisesRegex(ValueError, "^Context window exceeded$"):
            await run.model(knowledge=knowledge)
        error = RuntimeError("counter failed")
        run.count_result = error
        with self.assertRaises(RuntimeError) as caught:
            await run.model(knowledge=knowledge)
        self.assertIs(caught.exception, error)
        self.assertEqual(run.events, ["read", "count", "respond", "read", "count", "read", "count"])
        self.assertEqual(run.counted, [request, request, request])
        self.assertEqual(len(run.responses), 1)
        self.assertEqual(run.clock.samples, 2)
        self._assert_usage(run.budget, 1, 100, 260)

    async def test_b15_withholds_tool_proposed_by_last_affordable_model(self) -> None:
        run = _Run(limits=replace(_LIMITS, max_steps=1))
        decision = _parse_tool(await run.model())
        self.assertEqual(await run.tool(decision), "steps")
        self.assertEqual(await run.model(), "steps")
        self.assertEqual(run.events, ["read", "count", "respond", "read", "count"])
        self.assertEqual(len(run.responses), 1)
        self.assertEqual(run.clock.samples, 3)
        self.assertEqual(run.handler_calls, [])
        self.assertEqual(run.memory.records, ())
        self._assert_usage(run.budget, 1, 50, 160, reason="steps")

    async def test_b16_charges_revoked_dispatch_and_blocks_the_repeat(self) -> None:
        run = _Run(limits=replace(_LIMITS, max_consecutive_tool_calls=1))
        decision = _parse_tool(await run.model())
        run.grants = frozenset()
        self.assertEqual(await run.tool(decision), tool_failure("TOOL_UNAVAILABLE"))
        self._assert_usage(run.budget, 2, 50, 160, 1)
        run.grants = _CREATE
        decision = _parse_tool(await run.model())
        self.assertEqual(await run.tool(decision), "repetition")
        self.assertEqual(
            run.events, ["read", "count", "respond", "read", "dispatch", "read", "count", "respond"]
        )
        self.assertEqual(len(run.responses), 2)
        self.assertEqual(run.handler_calls, [])
        self._assert_usage(run.budget, 3, 100, 320, 1, "repetition")

    async def test_b17_preserves_charges_after_reply_and_handler_failures(self) -> None:
        run = _Run()
        run.response = "not JSON"
        reply = await run.model()
        with self.assertRaisesRegex(ValueError, "^Invalid agent decision$"):
            parse_agent_decision(reply)
        self.assertEqual(run.events, ["read", "count", "respond"])
        self._assert_usage(run.budget, 1, 50, 160)

        for error in (RuntimeError("responder failed"), CancelledError()):
            with self.subTest(error=type(error)):
                run = _Run()
                run.response_error = error
                with self.assertRaises(type(error)) as caught:
                    await run.model()
                self.assertIs(caught.exception, error)
                self.assertEqual(run.events, ["read", "count", "respond"])
                self._assert_usage(run.budget, 1, 50, 160)

        run = _Run()
        run.handler_error = RuntimeError("handler failed")
        decision = _parse_tool(await run.model())
        self.assertEqual(await run.tool(decision), tool_failure("TOOL_FAILED"))
        self.assertEqual(run.events, ["read", "count", "respond", "read", "dispatch", "handle"])
        self.assertEqual(len(run.handler_calls), 1)
        self.assertIs(type(run.handler_calls[0]), CreateTaskArgs)
        self._assert_usage(run.budget, 2, 50, 160, 1)

    async def test_b18_repetition_survives_memory_eviction_and_keeps_step_ready(self) -> None:
        run = _Run(limits=replace(_LIMITS, max_consecutive_tool_calls=17))
        first_record = None
        for attempt in range(1, 18):
            decision = _parse_tool(await run.model())
            outcome = await run.tool(decision)
            if not isinstance(outcome, dict):
                self.fail(f"Attempt {attempt} unexpectedly stopped with {outcome}")
            self.assertTrue(outcome["ok"])
            run.memory.record_tool(step_id="design", outcome=outcome, completed=False)
            if attempt == 1:
                first_record = run.memory.records[0]

        self.assertEqual(len(run.memory.records), 16)
        self.assertTrue(all(record is not first_record for record in run.memory.records))
        self.assertTrue(all(not record.completed for record in run.memory.records))
        self._assert_usage(run.budget, 34, 850, 2_720, 17)
        decision = _parse_tool(await run.model())
        self.assertEqual(await run.tool(decision), "repetition")
        self._assert_usage(run.budget, 35, 900, 2_880, 17, "repetition")
        self.assertEqual(len(run.memory.records), 16)
        self.assertEqual(run.memory.progress.ready_step_ids, ("design",))
        self.assertEqual(run.memory.progress.completed_step_ids, ())
        self.assertEqual(len(run.responses), 18)
        self.assertEqual(len(run.handler_calls), 17)
        self.assertEqual(
            run.events,
            ["read", "count", "respond", "read", "dispatch", "handle"] * 17
            + ["read", "count", "respond"],
        )
