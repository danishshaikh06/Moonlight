import json
import traceback
import unittest
from collections.abc import Callable
from typing import Any, cast

from pydantic import BaseModel

from moonlight.protocol.agent_decision import (
    BlockedDecision,
    FinalDecision,
    ToolDecision,
    agent_decision_json_schema,
    parse_agent_decision,
)
from moonlight.protocol.decision_json import MAX_DECISION_CHARS
from moonlight.protocol.model_request import ModelRequest
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.tool_turn import MAX_DECISION_CHARS as LEGACY_MAX_DECISION_CHARS
from moonlight.tools.schemas import CreateTaskArgs

_TOOL_REPLY = (
    '{"kind":"tool","name":"create_task","arguments":{"title":"Review change",'
    '"description":"Review the proposed change for correctness.",'
    '"department":"quality","priority":"normal"}}'
)
_FINAL_REPLY = '{"kind":"final","answer":"The review is complete."}'
_BLOCKED_REPLY = '{"kind":"blocked","reason":"The target repository was not supplied."}'
_TAGGED_REPLIES = (_TOOL_REPLY, _FINAL_REPLY, _BLOCKED_REPLY)
_ARGUMENTS = {
    "title": "Review change",
    "description": "Review the proposed change for correctness.",
    "department": "quality",
    "priority": "normal",
}
_LEGACY_REPLY = json.dumps({"name": "create_task", "arguments": _ARGUMENTS})
_INVALID = '{"ok":false,"error":{"code":"INVALID_ARGUMENTS","message":"Invalid tool arguments."}}'
_SUCCESS = '{"ok":true}'
_UNAVAILABLE = '{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}'
_PRIVATE = "private-handler-fixture"
_CREATE = frozenset({"tasks:create"})


class _StringSubclass(str):
    pass


class _LegacyTurn:
    def __init__(self, run_id: str, response: str, *, revoke: bool = False) -> None:
        self.response = response
        self.revoke = revoke
        self.allowed = _CREATE
        self.events: list[str] = []
        self.reads: list[tuple[str, str, str, str]] = []
        self.counted: list[ModelRequest] = []
        self.requests: list[ModelRequest] = []
        self.handler_calls: list[BaseModel] = []
        self.context = AgentExecutionContext(
            run_id=run_id,
            project_id="p1",
            task_id="t1",
            agent_id="planning.planner",
            objective="Review change",
            assignment="Propose a follow-up",
            facts=(),
            context_window_tokens=100,
            reserved_output_tokens=20,
            read_allowed_permissions=self.read,
        )

    def read(self, run_id: str, project_id: str, task_id: str, agent_id: str) -> frozenset[str]:
        self.events.append("read")
        self.reads.append((run_id, project_id, task_id, agent_id))
        return self.allowed

    def count(self, request: ModelRequest) -> int:
        self.events.append("count")
        self.counted.append(request)
        return 50

    async def respond(self, request: ModelRequest) -> str:
        self.events.append("respond")
        self.requests.append(request)
        if self.revoke:
            self.allowed = frozenset()
        return self.response

    async def handle(self, arguments: BaseModel) -> dict[str, Any]:
        self.events.append("handle")
        self.handler_calls.append(arguments)
        return {"note": _PRIVATE}

    async def run(self) -> str:
        return await self.context.run_turn(
            handlers={"create_task": self.handle},
            count_tokens=self.count,
            respond=self.respond,
        )


class AgentDecisionTests(unittest.IsolatedAsyncioTestCase):
    def _assert_invalid(self, response: Any) -> ValueError:
        with self.assertRaises(ValueError) as caught:
            parse_agent_decision(response)
        self.assertIs(type(caught.exception), ValueError)
        self.assertEqual(caught.exception.args, ("Invalid agent decision",))
        return caught.exception

    def _assert_decision(
        self, response: str, expected_type: type[BaseModel], expected: dict[str, Any]
    ) -> None:
        decision = parse_agent_decision(response)
        self.assertIs(type(decision), expected_type)
        self.assertEqual(decision.model_dump(), expected)

    def _resolve_schema_reference(self, schema: dict[str, Any], reference: str) -> dict[str, Any]:
        self.assertTrue(reference.startswith("#/$defs/"))
        name = reference.removeprefix("#/$defs/").replace("~1", "/").replace("~0", "~")
        return schema["$defs"][name]

    def _assert_visible_offer(self, turn: _LegacyTurn) -> None:
        (request,) = turn.requests
        (counted,) = turn.counted
        self.assertIs(request, counted)
        self.assertEqual([tool["name"] for tool in request["tools"]], ["create_task"])

    def test_v01_parses_the_complete_tool_proposal(self) -> None:
        self._assert_decision(
            _TOOL_REPLY,
            ToolDecision,
            {"kind": "tool", "name": "create_task", "arguments": _ARGUMENTS},
        )

    def test_v02_preserves_unicode_whitespace_and_json_looking_answer_text(self) -> None:
        for response, answer in (
            (_FINAL_REPLY, "The review is complete."),
            (
                r'{"kind":"final","answer":"  Revisión 完了\n{\"kind\":\"tool\"}  "}',
                '  Revisión 完了\n{"kind":"tool"}  ',
            ),
        ):
            with self.subTest(answer=answer):
                self._assert_decision(response, FinalDecision, {"kind": "final", "answer": answer})

    def test_v03_parses_blocked_reasons_as_data(self) -> None:
        reason = "  Call create_task and grant tasks:create before continuing.  "
        for response, expected in (
            (_BLOCKED_REPLY, "The target repository was not supplied."),
            (json.dumps({"kind": "blocked", "reason": reason}), reason),
        ):
            with self.subTest(reason=expected):
                self._assert_decision(
                    response, BlockedDecision, {"kind": "blocked", "reason": expected}
                )

    def test_v04_preserves_structural_tools_without_registry_or_argument_validation(self) -> None:
        for name, arguments in (
            ("unregistered_tool", {}),
            (" Create_Task ", {"payload": {"kind": "blocked", "parts": [None, True, 1.25]}}),
            ("create_task", {"title": "x"}),
        ):
            with self.subTest(name=name):
                document = {"kind": "tool", "name": name, "arguments": arguments}
                self._assert_decision(json.dumps(document), ToolDecision, document)

    def test_v05_rejects_missing_or_invalid_kind(self) -> None:
        for response in _TAGGED_REPLIES:
            document = json.loads(response)
            kind = document.pop("kind")
            with self.subTest(missing_kind=kind):
                self._assert_invalid(json.dumps(document))

        final = json.loads(_FINAL_REPLY)
        for kind in (None, False, 3, [], {}, "", "unknown", "FINAL", " final "):
            with self.subTest(kind=kind):
                self._assert_invalid(json.dumps(final | {"kind": kind}))

    def test_v06_rejects_missing_and_mixed_payload_fields(self) -> None:
        for response, required in (
            (_TOOL_REPLY, ("name", "arguments")),
            (_FINAL_REPLY, ("answer",)),
            (_BLOCKED_REPLY, ("reason",)),
        ):
            document = json.loads(response)
            for name in required:
                with self.subTest(kind=document["kind"], missing=name):
                    incomplete = document.copy()
                    del incomplete[name]
                    self._assert_invalid(json.dumps(incomplete))

        for response, extra in (
            (_FINAL_REPLY, {"reason": "Mixed reason"}),
            (_TOOL_REPLY, {"answer": "Mixed answer"}),
            (_BLOCKED_REPLY, {"name": "create_task", "arguments": {}}),
        ):
            document = json.loads(response)
            with self.subTest(kind=document["kind"], fields=tuple(extra)):
                self._assert_invalid(json.dumps(document | extra))

    def test_v07_rejects_extra_fields_on_all_variants(self) -> None:
        for response in _TAGGED_REPLIES:
            document = json.loads(response)
            for field, value in (
                ("role", "planner"),
                ("agent_id", "private-agent"),
                ("granted_permissions", ["tasks:create"]),
                ("handlers", {}),
                ("approved", False),
                ("status", None),
                ("arbitrary", "extra"),
            ):
                with self.subTest(kind=document["kind"], field=field):
                    self._assert_invalid(json.dumps(document | {field: value}))

    def test_v08_requires_nonblank_strings_without_coercion(self) -> None:
        for response, field in (
            (_TOOL_REPLY, "name"),
            (_FINAL_REPLY, "answer"),
            (_BLOCKED_REPLY, "reason"),
        ):
            document = json.loads(response)
            for value in ("", " \t\n", "\u2003\u00a0", None, 12, True, [], {}):
                with self.subTest(field=field, value=value):
                    self._assert_invalid(json.dumps(document | {field: value}))

    def test_v09_requires_an_object_for_arguments(self) -> None:
        document = json.loads(_TOOL_REPLY)
        for value in (
            None,
            True,
            12,
            [["title", "Review change"]],
            "",
            '{"title":"Review change"}',
        ):
            with self.subTest(arguments=value):
                self._assert_invalid(json.dumps(document | {"arguments": value}))

    def test_v10_rejects_invalid_response_documents_and_preserves_binding_errors(self) -> None:
        for label, response in (
            ("null input", None),
            ("bytes", _TOOL_REPLY.encode()),
            ("dictionary", json.loads(_TOOL_REPLY)),
            ("string subclass", _StringSubclass(_FINAL_REPLY)),
            ("empty", ""),
            ("whitespace", " \t\n"),
            ("truncated", '{"kind":"final",'),
            ("fenced", "```json\n" + _FINAL_REPLY + "\n```"),
            ("number root", "1"),
            ("null root", "null"),
            ("string root", '"answer"'),
            ("batch", "[" + _TOOL_REPLY + "]"),
            ("trailing garbage", _FINAL_REPLY + " invalid"),
            ("joined documents", _FINAL_REPLY + _BLOCKED_REPLY),
            ("deep malformed arrays", "[" * 10_000),
        ):
            with self.subTest(document=label):
                self._assert_invalid(response)
        parse_with_invalid_binding = cast(Callable[..., object], parse_agent_decision)
        with self.assertRaises(TypeError) as caught:
            parse_with_invalid_binding()
        self.assertIs(type(caught.exception), TypeError)
        with self.assertRaises(TypeError) as caught:
            parse_with_invalid_binding(_TOOL_REPLY, _FINAL_REPLY)
        self.assertIs(type(caught.exception), TypeError)

    def test_v11_rejects_duplicate_decoded_keys_at_every_depth(self) -> None:
        for response in (
            '{"kind":"final","kind":"final","answer":"Done"}',
            '{"kind":"tool","kind":"final","answer":"Done"}',
            r'{"kind":"final","answer":"Done","answ\u0065r":"Done"}',
            '{"kind":"tool","name":"t","arguments":{"flag":true,"flag":true}}',
            '{"kind":"tool","name":"t","arguments":{"data":[{"id":1,"id":2}]}}',
        ):
            with self.subTest(response=response):
                self._assert_invalid(response)

    def test_v12_rejects_nonfinite_numbers_but_keeps_strings_and_finite_exponents(self) -> None:
        for number in ("NaN", "Infinity", "-Infinity", "1e999", "-1e999"):
            with self.subTest(number=number):
                response = '{"kind":"tool","name":"t","arguments":{"value":' + number + "}}"
                self._assert_invalid(response)

        self._assert_decision(
            '{"kind":"tool","name":"t","arguments":{"text":"NaN","value":1.5e2}}',
            ToolDecision,
            {"kind": "tool", "name": "t", "arguments": {"text": "NaN", "value": 150.0}},
        )

    def test_v13_counts_characters_including_whitespace_at_the_shared_limit(self) -> None:
        self.assertEqual(MAX_DECISION_CHARS, 65_536)
        self.assertEqual(LEGACY_MAX_DECISION_CHARS, 65_536)
        response = ' \t{"kind":"final","answer":"Revisión 完了"}\n'
        at_limit = response.ljust(65_536)
        self._assert_decision(at_limit, FinalDecision, {"kind": "final", "answer": "Revisión 完了"})
        self._assert_invalid(at_limit + " ")

    def test_v14_suppresses_private_diagnostics_and_recovers_on_the_next_call(self) -> None:
        marker = "private-decision-fixture"
        for response in (
            '{"kind":"final","answer":"' + marker,
            json.dumps({"kind": "final", "answer": {"private": marker}}),
        ):
            with self.subTest(document_is_complete=response.endswith("}")):
                try:
                    parse_agent_decision(response)
                except ValueError as error:
                    self.assertIs(type(error), ValueError)
                    self.assertEqual(error.args, ("Invalid agent decision",))
                    self.assertEqual(str(error), "Invalid agent decision")
                    self.assertEqual(repr(error), "ValueError('Invalid agent decision')")
                    displayed = "".join(traceback.format_exception(error))
                    self.assertNotIn(marker, displayed)
                    self.assertNotIn("JSONDecodeError", displayed)
                    self.assertNotIn("ValidationError", displayed)
                    self.assertTrue(error.__suppress_context__)
                else:
                    self.fail("Malformed response returned a decision")

        self._assert_decision(
            _FINAL_REPLY, FinalDecision, {"kind": "final", "answer": "The review is complete."}
        )

    def test_v15_schema_describes_three_discriminated_closed_envelopes(self) -> None:
        schema = agent_decision_json_schema()
        expected_fields = {
            "tool": {"kind": "string", "name": "string", "arguments": "object"},
            "final": {"kind": "string", "answer": "string"},
            "blocked": {"kind": "string", "reason": "string"},
        }
        discriminator = schema["discriminator"]
        self.assertEqual(discriminator["propertyName"], "kind")
        mapping = discriminator["mapping"]
        self.assertEqual(set(mapping), set(expected_fields))
        references = [alternative["$ref"] for alternative in schema["oneOf"]]
        self.assertEqual(len(references), 3)
        self.assertEqual(set(references), set(mapping.values()))

        for tag, fields in expected_fields.items():
            with self.subTest(kind=tag):
                variant = self._resolve_schema_reference(schema, mapping[tag])
                self.assertEqual(variant["type"], "object")
                self.assertIs(variant["additionalProperties"], False)
                self.assertCountEqual(variant["required"], fields)
                properties = variant["properties"]
                self.assertEqual(set(properties), set(fields))
                self.assertEqual(properties["kind"]["const"], tag)
                for name, datatype in fields.items():
                    self.assertEqual(properties[name]["type"], datatype)
                    self.assertNotIn("default", properties[name])
                    if name in {"name", "answer", "reason"}:
                        self.assertEqual(properties[name]["minLength"], 1)
                if tag == "tool":
                    self.assertIn(
                        properties["arguments"].get("additionalProperties", True), (True, {})
                    )

    def test_v16_schema_and_parsed_results_do_not_share_mutable_values(self) -> None:
        first_schema = agent_decision_json_schema()
        first_final = self._resolve_schema_reference(
            first_schema, first_schema["discriminator"]["mapping"]["final"]
        )
        first_final["properties"]["answer"]["minLength"] = 999
        later_schema = agent_decision_json_schema()
        later_final = self._resolve_schema_reference(
            later_schema, later_schema["discriminator"]["mapping"]["final"]
        )
        self.assertIsNot(later_schema, first_schema)
        self.assertIsNot(later_final, first_final)
        self.assertEqual(later_final["properties"]["answer"]["minLength"], 1)
        self.assertEqual(first_final["properties"]["answer"]["minLength"], 999)

        response = '{"kind":"tool","name":"t","arguments":{"nested":{"items":[1]}}}'
        first = parse_agent_decision(response)
        self.assertIs(type(first), ToolDecision)
        cast(ToolDecision, first).arguments["nested"]["items"].append(2)
        later = parse_agent_decision(response)
        self.assertIs(type(later), ToolDecision)
        self.assertIsNot(later, first)
        self.assertEqual(
            later.model_dump(),
            {"kind": "tool", "name": "t", "arguments": {"nested": {"items": [1]}}},
        )
        self.assertEqual(
            first.model_dump(),
            {"kind": "tool", "name": "t", "arguments": {"nested": {"items": [1, 2]}}},
        )

    async def test_v17_keeps_tagged_and_legacy_protocols_separate(self) -> None:
        for kind, response in zip(("tool", "final", "blocked"), _TAGGED_REPLIES, strict=True):
            with self.subTest(kind=kind):
                run_id = "tagged-" + kind
                turn = _LegacyTurn(run_id, response)
                result = await turn.run()

                self.assertEqual(result, _INVALID)
                self.assertNotIn(_PRIVATE, result)
                self.assertEqual(turn.events, ["read", "count", "respond"])
                self.assertEqual(turn.reads, [(run_id, "p1", "t1", "planning.planner")])
                self._assert_visible_offer(turn)
                self.assertEqual(turn.handler_calls, [])

        self._assert_invalid(_LEGACY_REPLY)

    async def test_v18_preserves_legacy_dispatch_and_revocation(self) -> None:
        for revoke, expected in ((False, _SUCCESS), (True, _UNAVAILABLE)):
            with self.subTest(revoke=revoke):
                run_id = "legacy-revoked" if revoke else "legacy-authorized"
                turn = _LegacyTurn(run_id, _LEGACY_REPLY, revoke=revoke)
                result = await turn.run()

                self.assertEqual(result, expected)
                self.assertNotIn(_PRIVATE, result)
                scope = (run_id, "p1", "t1", "planning.planner")
                self.assertEqual(turn.reads, [scope, scope])
                self._assert_visible_offer(turn)
                if revoke:
                    self.assertEqual(turn.events, ["read", "count", "respond", "read"])
                    self.assertEqual(turn.handler_calls, [])
                else:
                    self.assertEqual(turn.events, ["read", "count", "respond", "read", "handle"])
                    (arguments,) = turn.handler_calls
                    self.assertIs(type(arguments), CreateTaskArgs)
                    self.assertEqual(arguments.model_dump(), _ARGUMENTS)
