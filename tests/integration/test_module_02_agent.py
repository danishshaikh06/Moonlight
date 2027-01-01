import asyncio
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from dataclasses import replace
from io import StringIO
from pathlib import Path
from typing import ClassVar
from unittest.mock import AsyncMock, Mock, patch

from examples import module_02_agent
from moonlight.protocol.agent_decision import BlockedDecision, parse_agent_decision
from moonlight.protocol.execution_plan import parse_execution_plan
from moonlight.protocol.model_request import ModelRequest
from moonlight.runtime.agent_loop import run_agent_loop
from moonlight.runtime.execution_context import AgentExecutionContext


class Module02CheckpointTests(unittest.TestCase):
    def test_l10_11_checkpoint_reports_exact_records_and_observed_counts(self) -> None:
        root = Path(__file__).resolve().parents[2]
        process = subprocess.run(
            [sys.executable, "examples/module_02_agent.py", "checkpoint"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stderr, "")
        self.assertEqual(
            json.loads(process.stdout),
            {
                "completed_step_ids": ["requirements", "verification"],
                "records": [
                    {
                        "title": "Define authentication requirements",
                        "description": "Document sign-in, sign-out, and account recovery requirements.",
                        "department": "planning",
                        "priority": "high",
                    },
                    {
                        "title": "Plan authentication verification",
                        "description": "Plan checks for the documented authentication requirements.",
                        "department": "quality",
                        "priority": "normal",
                    },
                ],
                "model_calls": 4,
                "handler_calls": 2,
                "admitted_steps": 6,
            },
        )


_ROOT = Path(__file__).resolve().parents[2]
_SCENARIOS = (
    "success",
    "other_project",
    "unknown_prerequisite",
    "cycle",
    "early_final",
    "hidden",
    "revoked",
    "invalid_arguments",
    "malformed",
    "blocked",
    "tool_failure",
    "missing_effect",
    "oversized",
    "steps",
    "tokens",
    "cost",
    "duration",
    "repetition",
    "cancelled",
)
_RECORDS = [
    {
        "title": "Design authentication",
        "description": "Define sign-in and session requirements.",
        "department": "planning",
        "priority": "high",
    },
    {
        "title": "Plan authentication API",
        "description": "Specify sign-in and session endpoints.",
        "department": "engineering",
        "priority": "high",
    },
    {
        "title": "Plan authentication UI",
        "description": "Specify sign-in forms and error states.",
        "department": "engineering",
        "priority": "normal",
    },
    {
        "title": "Plan authentication review",
        "description": "Check API and UI against the agreed design.",
        "department": "quality",
        "priority": "normal",
    },
]


def _invoke_example(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "examples/module_02_agent.py", *args],
        cwd=_ROOT,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )


class Module02DemonstrationTests(unittest.TestCase):
    demonstration: ClassVar[subprocess.CompletedProcess[str]]

    @classmethod
    def setUpClass(cls) -> None:
        cls.demonstration = _invoke_example("demonstrate")

    def _assert_public_streams(self, stdout: str, stderr: str) -> None:
        for text in (stdout, stderr):
            for private in (
                "T12_PRIVATE_FIXTURE",
                "T12_APPROVED_FACT",
                "T12_FINAL_ANSWER",
                "Planning phase.",
                "Action phase.",
                "Final phase.",
                "Traceback",
            ):
                self.assertNotIn(private, text)

    def _read_rows(
        self, process: subprocess.CompletedProcess[str]
    ) -> list[module_02_agent.DemonstrationRow]:
        self._assert_public_streams(process.stdout, process.stderr)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stderr, "")
        rows: list[module_02_agent.DemonstrationRow] = json.loads(process.stdout)
        self.assertIs(type(rows), list)
        for row in rows:
            self.assertIs(type(row), dict)
            self.assertEqual(
                set(row),
                {
                    "scenario",
                    "status",
                    "reason",
                    "tool_error_code",
                    "stop_reason",
                    "completed_step_ids",
                    "records",
                    "model_calls",
                    "handler_calls",
                    "verifier_calls",
                    "admitted_steps",
                    "tokens",
                    "cost_units",
                    "knowledge_seen",
                },
            )
            for value in (row["scenario"], row["status"], row["reason"]):
                self.assertIs(type(value), str)
            for value in (row["tool_error_code"], row["stop_reason"]):
                self.assertIn(type(value), (str, type(None)))
            for value in (
                row["model_calls"],
                row["handler_calls"],
                row["verifier_calls"],
                row["admitted_steps"],
                row["tokens"],
                row["cost_units"],
            ):
                self.assertIs(type(value), int)
                self.assertGreaterEqual(value, 0)
            self.assertIs(type(row["knowledge_seen"]), bool)
            self.assertIs(type(row["completed_step_ids"]), list)
            self.assertTrue(all(type(step_id) is str for step_id in row["completed_step_ids"]))
            self.assertIs(type(row["records"]), list)
            for record in row["records"]:
                self.assertIs(type(record), dict)
                self.assertEqual(set(record), {"title", "description", "department", "priority"})
                self.assertTrue(all(type(value) is str for value in record.values()))
        self.assertEqual(tuple(row["scenario"] for row in rows), _SCENARIOS)
        return rows

    def _assert_row(
        self,
        scenario: str,
        status: str,
        reason: str,
        counts: tuple[int, int, int, int],
        *,
        completed: tuple[str, ...] = (),
        records: int = 0,
        tool_error: str | None = None,
        stop: str | None = None,
        knowledge: bool = False,
    ) -> None:
        rows = self._read_rows(self.demonstration)
        row = rows[_SCENARIOS.index(scenario)]
        self.assertEqual((row["status"], row["reason"]), (status, reason))
        self.assertEqual((row["tool_error_code"], row["stop_reason"]), (tool_error, stop))
        self.assertEqual(row["completed_step_ids"], list(completed))
        self.assertEqual(row["records"], _RECORDS[:records])
        self.assertIs(row["knowledge_seen"], knowledge)
        self.assertEqual(
            (
                row["model_calls"],
                row["handler_calls"],
                row["verifier_calls"],
                row["admitted_steps"],
            ),
            counts,
        )
        if counts[0]:
            self.assertGreater(row["tokens"], 512 * counts[0])
            self.assertEqual(row["cost_units"], row["tokens"] + 512 * counts[0])
        else:
            self.assertEqual((row["tokens"], row["cost_units"]), (0, 0))

    def test_t12_01_success_verifies_join_and_sees_approved_knowledge(self) -> None:
        self._assert_row(
            "success",
            "completed",
            "final_answer",
            (6, 4, 4, 10),
            completed=("design", "api", "ui", "review"),
            records=4,
            knowledge=True,
        )

    def test_t12_02_foreign_knowledge_fails_before_action_admission(self) -> None:
        self._assert_row("other_project", "failed", "request_failed", (1, 0, 0, 1))

    def test_t12_03_invalid_plans_and_early_final_stop_before_unverified_effects(self) -> None:
        for scenario in ("unknown_prerequisite", "cycle"):
            with self.subTest(scenario=scenario):
                self._assert_row(scenario, "failed", "invalid_plan", (1, 0, 0, 1))
        with self.subTest(scenario="early_final"):
            self._assert_row(
                "early_final",
                "failed",
                "premature_final",
                (3, 1, 1, 4),
                completed=("design",),
                records=1,
            )

    def test_t12_04_tool_authority_and_argument_checks_withhold_handler_entry(self) -> None:
        for scenario, code in (
            ("hidden", "TOOL_UNAVAILABLE"),
            ("revoked", "TOOL_UNAVAILABLE"),
            ("invalid_arguments", "INVALID_ARGUMENTS"),
        ):
            with self.subTest(scenario=scenario):
                self._assert_row(scenario, "failed", "tool_error", (2, 0, 0, 3), tool_error=code)

    def test_t12_05_malformed_and_blocked_decisions_stop_before_tool_admission(self) -> None:
        for scenario, status, reason in (
            ("malformed", "failed", "invalid_decision"),
            ("blocked", "blocked", "model_blocked"),
        ):
            with self.subTest(scenario=scenario):
                self._assert_row(scenario, status, reason, (2, 0, 0, 2))

    def test_t12_06_tool_failure_and_missing_effect_stop_without_replay(self) -> None:
        with self.subTest(scenario="tool_failure"):
            self._assert_row(
                "tool_failure",
                "failed",
                "tool_error",
                (2, 1, 0, 3),
                tool_error="TOOL_FAILED",
            )
        with self.subTest(scenario="missing_effect"):
            self._assert_row(
                "missing_effect",
                "failed",
                "effect_unverified",
                (4, 3, 3, 7),
                completed=("design", "api"),
                records=2,
            )

    def test_t12_07_request_window_and_five_budget_denials_keep_prior_charges(self) -> None:
        with self.subTest(scenario="oversized"):
            self._assert_row("oversized", "failed", "request_failed", (0, 0, 0, 0))
        for scenario, counts in (
            ("steps", (2, 0, 0, 2)),
            ("tokens", (0, 0, 0, 0)),
            ("cost", (0, 0, 0, 0)),
            ("duration", (1, 0, 0, 1)),
        ):
            with self.subTest(scenario=scenario):
                self._assert_row(
                    scenario, "budget_exhausted", "budget_denied", counts, stop=scenario
                )
        with self.subTest(scenario="repetition"):
            self._assert_row(
                "repetition",
                "budget_exhausted",
                "budget_denied",
                (3, 1, 1, 4),
                stop="repetition",
                completed=("design",),
                records=1,
            )

    def test_t12_08_cancellation_preserves_the_unverified_write_and_charges(self) -> None:
        self._assert_row("cancelled", "cancelled", "cancelled", (2, 1, 0, 3), records=1)

    def test_f1_success_reply_has_the_exact_prerequisite_graph(self) -> None:
        plan = parse_execution_plan(module_02_agent._plan_reply("success"))
        self.assertEqual(
            {step.step_id: set(step.depends_on) for step in plan.steps},
            {
                "design": set(),
                "api": {"design"},
                "ui": {"design"},
                "review": {"api", "ui"},
            },
        )

    def test_f2_report_totals_match_admitted_model_inputs(self) -> None:
        rows, evidence = asyncio.run(module_02_agent._collect_demonstration())
        self.assertEqual(rows, self._read_rows(self.demonstration))
        self.assertEqual(tuple(entry.scenario for entry in evidence), _SCENARIOS)
        expected_counts = {"success": 6, "oversized": 0, "tokens": 0, "cost": 0, "duration": 1}
        for row, entry in zip(rows, evidence, strict=True):
            with self.subTest(scenario=entry.scenario):
                model_calls = len(entry.input_lengths)
                self.assertEqual(model_calls, row["model_calls"])
                if entry.scenario in expected_counts:
                    self.assertEqual(model_calls, expected_counts[entry.scenario])
                self.assertTrue(
                    all(type(length) is int and length > 0 for length in entry.input_lengths)
                )
                input_total = sum(entry.input_lengths)
                reserved_output = entry.output_allowance * model_calls
                self.assertEqual(row["tokens"], input_total + reserved_output)
                self.assertEqual(row["cost_units"], input_total + 2 * reserved_output)

    def test_f3_offline_reply_bound_preserves_model_admission_charges(self) -> None:
        allowance = 600
        plan = '{"steps":[{"step_id":"design","instruction":"Plan design","depends_on":[]}]}'
        self.assertLessEqual(len(plan), allowance)
        private_reason = "T12_PRIVATE_FIXTURE café"
        blocked_reply = json.dumps(
            {"kind": "blocked", "reason": private_reason}, ensure_ascii=False
        )

        for overflow, status, reason in (
            (0, "blocked", "model_blocked"),
            (1, "failed", "model_failed"),
        ):
            with self.subTest(overflow=overflow):
                reply = blocked_reply.ljust(allowance + overflow)
                self.assertEqual(len(reply), allowance + overflow)
                self.assertIsInstance(parse_agent_decision(reply), BlockedDecision)
                execution = AgentExecutionContext(
                    run_id=f"reply-bound-{overflow}",
                    project_id="authentication",
                    task_id="plan-authentication",
                    agent_id="planning.planner",
                    objective="Plan authentication",
                    assignment="Plan the design task",
                    facts=(),
                    context_window_tokens=8_000,
                    reserved_output_tokens=allowance,
                    read_allowed_permissions=lambda *_scope: frozenset({"tasks:create"}),
                )
                input_lengths: list[int] = []

                def count_tokens(request: ModelRequest) -> int:
                    length = len(json.dumps(request))
                    input_lengths.append(length)
                    return length

                respond = AsyncMock(side_effect=(plan, reply))
                handler = AsyncMock()
                verifier = Mock()
                stdout, stderr = StringIO(), StringIO()
                with redirect_stdout(stdout), redirect_stderr(stderr):
                    result = asyncio.run(
                        run_agent_loop(
                            execution=execution,
                            limits=module_02_agent._LIMITS,
                            handlers={"create_task": handler},
                            count_tokens=count_tokens,
                            respond=module_02_agent._bound_offline_responder(
                                respond, execution.reserved_output_tokens
                            ),
                            verify_effect=verifier,
                            clock_ns=lambda: 0,
                        )
                    )

                self.assertEqual((result.status, result.reason), (status, reason))
                self.assertEqual(result.completed_step_ids, ())
                self.assertIsNone(result.answer)
                self.assertEqual(respond.await_count, 2)
                self.assertEqual(len(input_lengths), 2)
                self.assertEqual(result.budget.steps, 2)
                self.assertEqual(result.budget.tokens, sum(input_lengths) + 2 * allowance)
                self.assertEqual(result.budget.cost_units, sum(input_lengths) + 4 * allowance)
                handler.assert_not_called()
                verifier.assert_not_called()
                self.assertEqual(stdout.getvalue(), "")
                self.assertEqual(stderr.getvalue(), "")

    def test_t12_09_report_validator_rejects_mismatches_without_partial_output(self) -> None:
        original_rows, original_evidence = asyncio.run(module_02_agent._collect_demonstration())
        for change in (
            "unchanged",
            "missing row",
            "wrong count",
            "wrong write",
            "wrong totals",
            "missing evidence",
            "extra evidence",
            "misaligned evidence",
            "wrong input length",
        ):
            with self.subTest(change=change):
                rows = deepcopy(original_rows)
                evidence = list(original_evidence)
                if change == "missing row":
                    rows.pop()
                elif change == "wrong count":
                    rows[0]["handler_calls"] += 1
                elif change == "wrong write":
                    rows[0]["records"][0]["title"] = "Design a different feature"
                elif change == "wrong totals":
                    rows[0]["tokens"] += 1
                    rows[0]["cost_units"] += 1
                elif change == "missing evidence":
                    evidence.pop()
                elif change == "extra evidence":
                    evidence.append(evidence[0])
                elif change == "misaligned evidence":
                    evidence[0], evidence[1] = evidence[1], evidence[0]
                elif change == "wrong input length":
                    first, *remaining = evidence[0].input_lengths
                    evidence[0] = replace(evidence[0], input_lengths=(first + 1, *remaining))
                stdout, stderr = StringIO(), StringIO()
                with (
                    patch.object(
                        module_02_agent, "_collect_demonstration", return_value=(rows, evidence)
                    ),
                    redirect_stdout(stdout),
                    redirect_stderr(stderr),
                ):
                    exit_status = module_02_agent.main(["demonstrate"])
                if change == "unchanged":
                    self.assertEqual(exit_status, 0)
                    self.assertEqual(json.loads(stdout.getvalue()), original_rows)
                    self.assertEqual(stderr.getvalue(), "")
                else:
                    self.assertEqual(exit_status, 1)
                    self.assertEqual(stdout.getvalue(), "")
                    self.assertEqual(stderr.getvalue(), "Demonstration failed.\n")
                self._assert_public_streams(stdout.getvalue(), stderr.getvalue())

    def test_t12_10_invalid_arguments_and_fresh_process_repeatability(self) -> None:
        for args in ((), ("unknown",), ("demonstrate", "extra")):
            with self.subTest(args=args):
                process = _invoke_example(*args)
                self.assertEqual(process.returncode, 2)
                self.assertEqual(process.stdout, "")
                self.assertEqual(
                    process.stderr,
                    "Usage: python examples/module_02_agent.py {checkpoint|demonstrate}\n",
                )
                self._assert_public_streams(process.stdout, process.stderr)
        self.assertEqual(
            self._read_rows(_invoke_example("demonstrate")), self._read_rows(self.demonstration)
        )
