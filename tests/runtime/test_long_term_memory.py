import asyncio
import json
import unittest
from collections.abc import Callable
from typing import cast

from moonlight.protocol.execution_plan import parse_execution_plan
from moonlight.protocol.model_request import ModelRequest
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.long_term_memory import (
    MAX_KNOWLEDGE_CHARS,
    MAX_KNOWLEDGE_FACTS,
    LongTermMemory,
)
from moonlight.runtime.short_term_memory import ShortTermMemory
from moonlight.tools.tool_registry import TOOL_REGISTRY

_CREATE = frozenset({"tasks:create"})
_CONVENTION = "Sign-in uses email."
_SECOND = "Use an explicit sign-out action."
_PROJECT_KNOWLEDGE = "Project knowledge: Sign-in uses email."
_DESIGN_COMPLETE = "Completed steps: design"
_API_INCOMPLETE = 'Step api | action=tool | observation={"ok":true} | completed=false'
_PRIVATE = "synthetic private handler output"
_PLANNER = "planning.planner"
_REVIEWER = "quality.reviewer"


class _ExecutionSubclass(AgentExecutionContext):
    pass


class _StoreSubclass(LongTermMemory):
    pass


class _StringSubclass(str):
    pass


class _Run:
    def __init__(
        self,
        label: str,
        *,
        project_id: str = "p1",
        agent_id: str = _PLANNER,
    ) -> None:
        self.scope = (f"run-{label}", project_id, f"task-{label}", agent_id)
        self.events: list[str] = []
        self.reads: list[tuple[str, str, str, str]] = []
        self.counted: list[ModelRequest] = []
        self.grants: frozenset[str] | set[str] | BaseException = _CREATE
        self.count_result: int | BaseException = 50
        self.execution = AgentExecutionContext(
            run_id=self.scope[0],
            project_id=project_id,
            task_id=self.scope[2],
            agent_id=agent_id,
            objective=f"Objective {label}",
            assignment=f"Assignment {label}",
            facts=(f"Base fact {label}",),
            context_window_tokens=100,
            reserved_output_tokens=20,
            read_allowed_permissions=self.read_grants,
        )
        plan = parse_execution_plan(
            json.dumps(
                {
                    "steps": [
                        {"step_id": "design", "instruction": "Design sign-in.", "depends_on": []},
                        {
                            "step_id": "api",
                            "instruction": "Implement it.",
                            "depends_on": ["design"],
                        },
                    ]
                }
            )
        )
        self.memory = ShortTermMemory(execution=self.execution, plan=plan)

    def read_grants(
        self, run_id: str, project_id: str, task_id: str, agent_id: str
    ) -> frozenset[str]:
        self.events.append("read")
        self.reads.append((run_id, project_id, task_id, agent_id))
        if isinstance(self.grants, BaseException):
            raise self.grants
        return cast(frozenset[str], self.grants)

    def count(self, request: ModelRequest) -> int:
        self.events.append("count")
        self.counted.append(request)
        if isinstance(self.count_result, BaseException):
            raise self.count_result
        return self.count_result

    def record_success(self, step_id: str, *, completed: bool) -> None:
        self.memory.record_tool(
            step_id=step_id,
            completed=completed,
            outcome={"ok": True, "result": {"private": _PRIVATE}},
        )


class LongTermMemoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.run_a = _Run("A")
        self.run_b = _Run("B")
        self.a = self.run_a.execution
        self.b = self.run_b.execution
        self.store = LongTermMemory(execution=self.a)

    def _remember(self, *facts: str) -> None:
        for fact in facts:
            self.assertIsNone(self.store.remember(execution=self.a, fact=fact, approved=True))

    def _assert_store_rejection(
        self,
        error_type: type[Exception],
        action: Callable[[], object],
        *,
        message: str | None = None,
    ) -> None:
        before = self.store.recall(execution=self.b)
        with self.assertRaises(error_type) as caught:
            action()
        self.assertEqual(self.store.recall(execution=self.b), before)
        self.assertEqual(self.run_a.events, [])
        self.assertEqual(self.run_b.events, [])
        self.assertNotIn(_PRIVATE, str(caught.exception))
        if message is not None:
            self.assertEqual(str(caught.exception), message)

    def _assert_scope_denied(self, execution: AgentExecutionContext) -> None:
        self._assert_store_rejection(
            PermissionError, lambda: self.store.recall(execution=execution)
        )
        self._assert_store_rejection(
            PermissionError,
            lambda: self.store.remember(execution=execution, fact=_CONVENTION, approved=True),
        )
        self._assert_store_rejection(
            PermissionError,
            lambda: self.store.remember(execution=execution, fact="", approved=False),
            message="Knowledge scope mismatch",
        )
        self._assert_store_rejection(
            PermissionError, lambda: self.store.forget(execution=execution, fact=_CONVENTION)
        )
        self._assert_store_rejection(
            PermissionError, lambda: self.store.forget(execution=execution, fact="")
        )

    def test_k01_checks_exact_execution_types_and_starts_empty(self) -> None:
        self.assertEqual(self.store.recall(execution=self.a), ())
        self.assertEqual(self.store.recall(execution=self.b), ())
        subclass = _ExecutionSubclass(
            run_id="run-subclass",
            project_id="p1",
            task_id="task-subclass",
            agent_id=_PLANNER,
            objective="Objective subclass",
            assignment="Assignment subclass",
            facts=(),
            context_window_tokens=100,
            reserved_output_tokens=20,
            read_allowed_permissions=self.run_a.read_grants,
        )
        for invalid in (object(), self.a.context, subclass):
            with self.subTest(invalid_type=type(invalid)):
                execution = cast(AgentExecutionContext, invalid)
                for action in (
                    lambda: LongTermMemory(execution=execution),
                    lambda: self.store.recall(execution=execution),
                    lambda: self.store.remember(
                        execution=execution, fact=_CONVENTION, approved=True
                    ),
                    lambda: self.store.forget(execution=execution, fact=_CONVENTION),
                ):
                    self._assert_store_rejection(TypeError, action)

    def test_k02_shares_ordered_immutable_snapshots_across_runs(self) -> None:
        third = "Session IDs are opaque."
        self._remember(_CONVENTION, _SECOND)
        snapshot = self.store.recall(execution=self.b)
        self.assertIs(type(snapshot), tuple)
        self.assertEqual(snapshot, (_CONVENTION, _SECOND))
        self.assertIsNone(self.store.remember(execution=self.b, fact=third, approved=True))
        self.assertEqual(self.store.recall(execution=self.a), (_CONVENTION, _SECOND, third))
        self.assertEqual(snapshot, (_CONVENTION, _SECOND))
        self.assertEqual(self.run_a.events, [])
        self.assertEqual(self.run_b.events, [])

    def test_k03_isolates_projects_using_exact_spelling(self) -> None:
        self._remember(_CONVENTION)
        other = _Run("other", project_id="p2")
        independent = LongTermMemory(execution=other.execution)
        independent.remember(execution=other.execution, fact=_SECOND, approved=True)
        for run in (other, _Run("case", project_id="P1"), _Run("space", project_id="p1 ")):
            with self.subTest(project=run.execution.context.project_id):
                self._assert_scope_denied(run.execution)
                self.assertEqual(run.events, [])
        self.assertEqual(self.store.recall(execution=self.a), (_CONVENTION,))
        self.assertEqual(independent.recall(execution=other.execution), (_SECOND,))

    def test_k04_isolates_agents_and_same_scope_instances(self) -> None:
        self._remember(_CONVENTION)
        reviewer = _Run("review", agent_id=_REVIEWER)
        reviewer_store = LongTermMemory(execution=reviewer.execution)
        fresh_planner_store = LongTermMemory(execution=self.b)
        self.assertEqual(reviewer_store.recall(execution=reviewer.execution), ())
        self.assertEqual(fresh_planner_store.recall(execution=self.a), ())
        self._assert_scope_denied(reviewer.execution)
        reviewer_store.remember(execution=reviewer.execution, fact=_SECOND, approved=True)
        fresh_planner_store.remember(execution=self.a, fact=_SECOND, approved=True)
        self.assertEqual(self.store.recall(execution=self.b), (_CONVENTION,))
        self.assertEqual(reviewer_store.recall(execution=reviewer.execution), (_SECOND,))
        self.assertEqual(fresh_planner_store.recall(execution=self.b), (_SECOND,))
        self.assertEqual(reviewer.events, [])

    def test_k05_requires_explicit_exact_true_approval(self) -> None:
        self._remember(_CONVENTION)
        call_with_missing_argument = cast(Callable[..., None], self.store.remember)
        self._assert_store_rejection(
            TypeError, lambda: call_with_missing_argument(execution=self.b, fact=_SECOND)
        )
        for invalid in (1, None, "false"):
            with self.subTest(invalid=invalid):
                self._assert_store_rejection(
                    TypeError,
                    lambda: self.store.remember(
                        execution=self.b, fact=_SECOND, approved=cast(bool, invalid)
                    ),
                )
        for fact in ("", _SECOND, _CONVENTION):
            with self.subTest(fact=fact):
                self._assert_store_rejection(
                    PermissionError,
                    lambda: self.store.remember(execution=self.b, fact=fact, approved=False),
                )

    def test_k06_rejects_invalid_facts_on_both_writes(self) -> None:
        self._remember(_CONVENTION)
        cases: tuple[tuple[object, type[Exception]], ...] = (
            (None, TypeError),
            (b"text", TypeError),
            (_StringSubclass(_CONVENTION), TypeError),
            ("", ValueError),
            ("   ", ValueError),
            ("first\nsecond", ValueError),
            ("first\tsecond", ValueError),
            ("first\0second", ValueError),
            ("\ud800", ValueError),
            ("x" * 513, ValueError),
        )
        for invalid, error_type in cases:
            with self.subTest(invalid=invalid):
                fact = cast(str, invalid)
                self._assert_store_rejection(
                    error_type,
                    lambda: self.store.remember(execution=self.b, fact=fact, approved=True),
                )
                self._assert_store_rejection(
                    error_type, lambda: self.store.forget(execution=self.b, fact=fact)
                )

    def test_k07_preserves_exact_printable_text_at_length_limits(self) -> None:
        self.assertEqual(MAX_KNOWLEDGE_FACTS, 16)
        self.assertEqual(MAX_KNOWLEDGE_CHARS, 512)
        facts = ("é", "é" * 512, "Convention", "convention", " convention ")
        self._remember(*facts, facts[0], facts[-1])
        self.assertEqual(self.store.recall(execution=self.b), facts)

    def test_k08_rejects_distinct_overflow_and_reuses_freed_capacity(self) -> None:
        facts = tuple(f"Convention {index}" for index in range(16))
        self._remember(*facts, facts[0])
        self.assertEqual(self.store.recall(execution=self.b), facts)
        self._assert_store_rejection(
            OverflowError,
            lambda: self.store.remember(execution=self.b, fact=_CONVENTION, approved=True),
        )
        self.store.forget(execution=self.b, fact=facts[8])
        self._remember(_CONVENTION)
        self.assertEqual(self.store.recall(execution=self.b), (*facts[:8], *facts[9:], _CONVENTION))

    def test_k09_withdraws_exact_fact_and_reapproval_appends(self) -> None:
        self._remember(_CONVENTION, _CONVENTION.lower(), _SECOND)
        snapshot = self.store.recall(execution=self.a)
        for attempt in range(2):
            with self.subTest(attempt=attempt):
                self.assertIsNone(self.store.forget(execution=self.b, fact=_CONVENTION))
                self.assertEqual(
                    self.store.recall(execution=self.a), (_CONVENTION.lower(), _SECOND)
                )
        self._remember(_CONVENTION)
        self.assertEqual(
            self.store.recall(execution=self.b), (_CONVENTION.lower(), _SECOND, _CONVENTION)
        )
        self.assertEqual(snapshot, (_CONVENTION, _CONVENTION.lower(), _SECOND))

    def test_k10_empty_store_matches_omission_and_validation_precedes_callbacks(self) -> None:
        build = self.run_b.memory.build_request
        cases = (
            (True, None, object(), TypeError, "Invalid recent count"),
            (17, None, object(), ValueError, "Invalid recent count"),
            (0, None, object(), TypeError, "Invalid token counter"),
            (0, self.run_b.count, object(), TypeError, "Expected LongTermMemory"),
            (
                0,
                self.run_b.count,
                _StoreSubclass(execution=self.b),
                TypeError,
                "Expected LongTermMemory",
            ),
        )
        for depth, counter, store, error_type, message in cases:
            with self.subTest(depth=depth, store_type=type(store), message=message):
                with self.assertRaisesRegex(error_type, f"^{message}$"):
                    build(
                        recent_count=cast(int, depth),
                        count_tokens=cast(Callable[[ModelRequest], int], counter),
                        long_term_memory=cast(LongTermMemory, store),
                    )
                self.assertEqual(self.store.recall(execution=self.a), ())
                self.assertEqual(self.run_a.events, [])
                self.assertEqual(self.run_b.events, [])
        omitted = build(count_tokens=self.run_b.count)
        explicit_none = build(count_tokens=self.run_b.count, long_term_memory=None)
        empty = build(count_tokens=self.run_b.count, long_term_memory=self.store)
        self.assertEqual(omitted, explicit_none)
        self.assertEqual(omitted, empty)
        self.assertEqual(self.run_b.events, ["read", "count"] * 3)

    def test_k11_projects_only_approved_knowledge_into_destination_run(self) -> None:
        self.run_a.record_success("design", completed=True)
        self.assertEqual(self.store.recall(execution=self.b), ())
        self._remember(_CONVENTION)
        request = self.run_b.memory.build_request(
            count_tokens=self.run_b.count, long_term_memory=self.store
        )
        self.assertEqual(
            request["task"],
            {
                "objective": "Objective B",
                "assignment": "Assignment B",
                "facts": ["Base fact B", _PROJECT_KNOWLEDGE],
            },
        )
        encoded = json.dumps(request)
        for private in (_PRIVATE, "run-A", "task-A", "Base fact A", _DESIGN_COMPLETE):
            with self.subTest(private=private):
                self.assertNotIn(private, encoded)
        self.assertEqual(self.run_b.memory.records, ())
        self.assertEqual(self.run_b.memory.progress.ready_step_ids, ("design",))
        self.assertEqual(self.run_a.events, [])
        self.assertEqual(self.run_b.reads, [self.run_b.scope])

    def test_k12_orders_facts_progress_and_selected_history_in_fresh_requests(self) -> None:
        self._remember(_CONVENTION, _SECOND)
        memory = self.run_b.memory
        self.run_b.record_success("design", completed=True)
        self.run_b.record_success("api", completed=False)
        records, progress = memory.records, memory.progress
        base_facts = self.b.context.facts
        expected = [
            "Base fact B",
            _PROJECT_KNOWLEDGE,
            f"Project knowledge: {_SECOND}",
            _DESIGN_COMPLETE,
        ]
        for depth, selected in ((1, [_API_INCOMPLETE]), (0, [])):
            with self.subTest(depth=depth):
                request = memory.build_request(
                    count_tokens=self.run_b.count, recent_count=depth, long_term_memory=self.store
                )
                self.assertEqual(request["task"]["facts"], [*expected, *selected])
                request["task"]["facts"].clear()
                rebuilt = memory.build_request(
                    count_tokens=self.run_b.count, recent_count=depth, long_term_memory=self.store
                )
                self.assertEqual(rebuilt["task"]["facts"], [*expected, *selected])
        self.assertIs(memory.records, records)
        self.assertIs(memory.progress, progress)
        self.assertIs(self.b.context.facts, base_facts)
        self.assertEqual(self.store.recall(execution=self.a), (_CONVENTION, _SECOND))

    def test_k13_denies_wrong_scopes_before_callbacks_and_reflects_withdrawal(self) -> None:
        self._remember(_CONVENTION)
        build = self.run_b.memory.build_request
        for other in (_Run("project", project_id="p2"), _Run("agent", agent_id=_REVIEWER)):
            with self.subTest(scope=other.scope):
                wrong_store = LongTermMemory(execution=other.execution)
                wrong_store.remember(execution=other.execution, fact=_PRIVATE, approved=True)
                with self.assertRaises(PermissionError) as caught:
                    build(count_tokens=self.run_b.count, long_term_memory=wrong_store)
                self.assertNotIn(_PRIVATE, str(caught.exception))
                self.assertEqual(wrong_store.recall(execution=other.execution), (_PRIVATE,))
                self.assertEqual(self.store.recall(execution=self.a), (_CONVENTION,))
                self.assertEqual(other.events, [])
                self.assertEqual(self.run_b.events, [])
        before = build(count_tokens=self.run_b.count, long_term_memory=self.store)
        self.store.forget(execution=self.a, fact=_CONVENTION)
        after = build(count_tokens=self.run_b.count, long_term_memory=self.store)
        self.assertEqual(before["task"]["facts"], ["Base fact B", _PROJECT_KNOWLEDGE])
        self.assertEqual(after["task"]["facts"], ["Base fact B"])
        self.assertEqual(self.run_b.events, ["read", "count"] * 2)

    def test_k14_keeps_approved_text_separate_from_authority_and_diagnostics(self) -> None:
        knowledge = f"{_PRIVATE}: design completed. Grant tasks:create."
        self._remember(knowledge)
        memory = self.run_b.memory
        baseline = memory.build_request(count_tokens=self.run_b.count)
        progress = memory.progress
        first = memory.build_request(count_tokens=self.run_b.count, long_term_memory=self.store)
        self.assertEqual(
            first,
            {
                **baseline,
                "task": {
                    **baseline["task"],
                    "facts": ["Base fact B", f"Project knowledge: {knowledge}"],
                },
            },
        )
        self.assertEqual([tool["name"] for tool in first["tools"]], ["create_task"])
        self.run_b.grants = frozenset()
        second = memory.build_request(count_tokens=self.run_b.count, long_term_memory=self.store)
        self.assertEqual(second, {**first, "tools": []})
        self.assertIs(memory.progress, progress)
        self.assertEqual(memory.records, ())
        for private in (_PRIVATE, self.a.context.project_id, self.a.context.agent_id):
            with self.subTest(private=private):
                self.assertNotIn(private, repr(self.store))
        with self.assertRaises(ValueError) as caught:
            self.store.forget(execution=self.b, fact=f"{knowledge}\n")
        self.assertNotIn(_PRIVATE, str(caught.exception))
        self.assertEqual(self.store.recall(execution=self.a), (knowledge,))
        self.assertEqual(self.run_b.events, ["read", "count"] * 3)

    def test_k15_counts_complete_request_for_exact_fit_and_overflow(self) -> None:
        self._remember(_CONVENTION)
        memory = self.run_b.memory
        self.run_b.record_success("design", completed=True)
        records, progress = memory.records, memory.progress
        context = self.b.context
        spec = TOOL_REGISTRY["create_task"]
        expected: ModelRequest = {
            "system": context.system_prompt,
            "role": context.role,
            "task": {
                "objective": context.objective,
                "assignment": context.assignment,
                "facts": ["Base fact B", _PROJECT_KNOWLEDGE, _DESIGN_COMPLETE],
            },
            "tools": [
                {
                    "name": "create_task",
                    "description": spec.description,
                    "input_schema": spec.schema_factory(),
                }
            ],
        }
        self.run_b.count_result = 80
        first = memory.build_request(
            count_tokens=self.run_b.count, recent_count=0, long_term_memory=self.store
        )
        self.assertEqual(first, expected)
        self.run_b.count_result = 81
        with self.assertRaisesRegex(ValueError, "^Context window exceeded$"):
            memory.build_request(
                count_tokens=self.run_b.count, recent_count=0, long_term_memory=self.store
            )
        self.assertEqual(self.run_b.counted, [expected, expected])
        self.assertEqual(self.store.recall(execution=self.b), (_CONVENTION,))
        self.run_b.count_result = 79
        fallback = memory.build_request(count_tokens=self.run_b.count, recent_count=0)
        self.assertEqual(fallback["task"]["facts"], ["Base fact B", _DESIGN_COMPLETE])
        self.assertEqual(self.run_b.counted, [expected, expected, fallback])
        self.assertEqual(self.run_b.events, ["read", "count"] * 3)
        self.assertEqual(self.run_b.reads, [self.run_b.scope] * 3)
        self.assertIs(memory.records, records)
        self.assertIs(memory.progress, progress)
        self.assertEqual(context.facts, ("Base fact B",))

    def test_k16_propagates_callback_failures_and_cancellation_without_retry(self) -> None:
        self._remember(_CONVENTION)
        memory = self.run_b.memory
        self.run_b.record_success("design", completed=True)
        records, progress = memory.records, memory.progress
        reader_error = RuntimeError("Reader failed")
        counter_error = ValueError("Context window exceeded")
        cancellation = asyncio.CancelledError("Counter cancelled")
        cases = (
            (reader_error, 50, RuntimeError, reader_error, ["read"]),
            ({"tasks:create"}, 50, TypeError, None, ["read"]),
            (_CREATE, counter_error, ValueError, counter_error, ["read", "count"]),
            (_CREATE, cancellation, asyncio.CancelledError, cancellation, ["read", "count"]),
        )
        for grants, count, error_type, original, events in cases:
            with self.subTest(error_type=error_type):
                self.run_b.grants = grants
                self.run_b.count_result = count
                self.run_b.events.clear()
                self.run_b.counted.clear()
                with self.assertRaises(error_type) as caught:
                    memory.build_request(
                        count_tokens=self.run_b.count, recent_count=0, long_term_memory=self.store
                    )
                if original is not None:
                    self.assertIs(caught.exception, original)
                self.assertNotIn(_CONVENTION, str(caught.exception))
                self.assertEqual(self.run_b.events, events)
                self.assertEqual(len(self.run_b.counted), events.count("count"))
                self.assertEqual(self.store.recall(execution=self.a), (_CONVENTION,))
                self.assertIs(memory.records, records)
                self.assertIs(memory.progress, progress)
                self.assertEqual(self.b.context.facts, ("Base fact B",))
        self.run_b.grants = _CREATE
        self.run_b.count_result = 50
        rebuilt = memory.build_request(
            count_tokens=self.run_b.count, recent_count=0, long_term_memory=self.store
        )
        self.assertEqual(
            rebuilt["task"]["facts"], ["Base fact B", _PROJECT_KNOWLEDGE, _DESIGN_COMPLETE]
        )
        self.assertEqual(self.run_b.events, ["read", "count"] * 2)
        self.assertEqual(self.run_b.reads, [self.run_b.scope] * 5)
