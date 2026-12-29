import asyncio
import json
import unittest
from collections.abc import Awaitable, Callable
from dataclasses import replace
from typing import Any, cast

from pydantic import BaseModel

from moonlight.protocol.model_request import AgentContext, ModelRequest
from moonlight.runtime.tool_turn import run_tool_turn
from moonlight.tools.schemas import CreateTaskArgs
from moonlight.tools.tool_registry import TOOL_REGISTRY

_SUCCESS = '{"ok":true}'
_UNAVAILABLE = '{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}'
_INVALID = '{"ok":false,"error":{"code":"INVALID_ARGUMENTS","message":"Invalid tool arguments."}}'
_FAILED = '{"ok":false,"error":{"code":"TOOL_FAILED","message":"Tool execution failed."}}'
_GRANTS = frozenset({"tasks:create"})
_TIMEOUT = 2.0
_ARGUMENTS = {
    "title": "Review change",
    "description": "Review the proposed change for correctness.",
    "department": "quality",
    "priority": "normal",
}
_DECISION = json.dumps({"name": "create_task", "arguments": _ARGUMENTS})
_CONTEXT = AgentContext(
    project_id="private-project",
    task_id="private-task",
    agent_id="private-agent",
    role="reviewer",
    system_prompt="Review only the assigned change.",
    objective="Check the change",
    assignment="Record a follow-up task",
    facts=("Review evidence for this change.",),
)


class _StringSubclass(str):
    pass


class _Turn:
    def __init__(
        self, *, grants: frozenset[str] = _GRANTS, response: Any = _DECISION, tokens: int = 80
    ) -> None:
        self.grants = grants
        self.response = response
        self.tokens = tokens
        self.events: list[str] = []
        self.counted: list[ModelRequest] = []
        self.received: list[ModelRequest] = []
        self.handled: list[BaseModel] = []

    def get_grants(self) -> frozenset[str]:
        self.events.append("grants")
        return self.grants

    def count(self, request: ModelRequest) -> int:
        self.events.append("count")
        self.counted.append(request)
        return self.tokens

    async def respond(self, request: ModelRequest) -> str:
        self.events.append("respond")
        self.received.append(request)
        return self.response

    async def handle(self, arguments: BaseModel) -> dict[str, Any]:
        self.events.append("handle")
        self.handled.append(arguments)
        return {"note": "private-handler-note", "opaque": object()}

    def keywords(self) -> dict[str, Any]:
        return {
            "get_grants": self.get_grants,
            "handlers": {"create_task": self.handle},
            "context_window_tokens": 100,
            "reserved_output_tokens": 20,
            "count_tokens": self.count,
            "respond": self.respond,
        }

    async def run(self, context: AgentContext = _CONTEXT, **overrides: Any) -> str:
        return await run_tool_turn(context, **(self.keywords() | overrides))


class ToolTurnTests(unittest.IsolatedAsyncioTestCase):
    async def test_u01_executes_one_advertised_call_and_returns_status_only(self) -> None:
        turn = _Turn()
        result = await turn.run()

        self.assertEqual(result, _SUCCESS)
        self.assertEqual(turn.events, ["grants", "count", "respond", "grants", "handle"])
        (request,) = turn.received
        self.assertIs(turn.counted[0], request)
        spec = TOOL_REGISTRY["create_task"]
        self.assertEqual(
            request,
            {
                "system": "Review only the assigned change.",
                "role": "reviewer",
                "task": {
                    "objective": "Check the change",
                    "assignment": "Record a follow-up task",
                    "facts": ["Review evidence for this change."],
                },
                "tools": [
                    {
                        "name": "create_task",
                        "description": spec.description,
                        "input_schema": spec.schema_factory(),
                    }
                ],
            },
        )
        (arguments,) = turn.handled
        self.assertIs(type(arguments), CreateTaskArgs)
        self.assertEqual(arguments.model_dump(), _ARGUMENTS)

    async def test_u02_accepts_budget_equality_and_stops_on_overflow(self) -> None:
        for tokens in (80, 81):
            with self.subTest(tokens=tokens):
                turn = _Turn(tokens=tokens)
                if tokens == 80:
                    self.assertEqual(await turn.run(), _SUCCESS)
                    self.assertEqual(
                        turn.events, ["grants", "count", "respond", "grants", "handle"]
                    )
                else:
                    with self.assertRaisesRegex(ValueError, "^Context window exceeded$"):
                        await turn.run()
                    self.assertEqual(turn.events, ["grants", "count"])

    async def test_u03_rejects_unknown_hidden_and_inexact_names(self) -> None:
        for name, grants in (
            ("unknown_tool", _GRANTS),
            ("Create_Task", _GRANTS),
            (" create_task ", _GRANTS),
            ("create_task", frozenset()),
        ):
            with self.subTest(name=name, grants=grants):
                response = json.dumps({"name": name, "arguments": _ARGUMENTS})
                turn = _Turn(grants=grants, response=response)
                self.assertEqual(
                    await turn.run(handlers={"create_task": turn.handle, name: turn.handle}),
                    _UNAVAILABLE,
                )
                self.assertEqual(turn.events, ["grants", "count", "respond"])

    async def test_u04_rechecks_revoked_grants_before_argument_validation(self) -> None:
        for arguments in (_ARGUMENTS, {}):
            with self.subTest(arguments=arguments):
                turn = _Turn(response=json.dumps({"name": "create_task", "arguments": arguments}))

                async def revoke(request: ModelRequest) -> str:
                    decision = await turn.respond(request)
                    turn.grants = frozenset()
                    return decision

                self.assertEqual(await turn.run(respond=revoke), _UNAVAILABLE)
                self.assertEqual(
                    [tool["name"] for tool in turn.received[0]["tools"]], ["create_task"]
                )
                self.assertEqual(turn.events, ["grants", "count", "respond", "grants"])

    async def test_u05_ignores_forged_visibility_even_with_a_new_grant(self) -> None:
        turn = _Turn(grants=frozenset())

        async def forge_visibility(request: ModelRequest) -> str:
            decision = await turn.respond(request)
            self.assertEqual(request["tools"], [])
            request["tools"].append(
                {"name": "create_task", "description": "Forged definition", "input_schema": {}}
            )
            turn.grants = _GRANTS
            return decision

        self.assertEqual(await turn.run(respond=forge_visibility), _UNAVAILABLE)
        self.assertEqual(turn.events, ["grants", "count", "respond"])

    async def test_u06_rejects_invalid_documents(self) -> None:
        for label, response in (
            ("null callback result", None),
            ("bytes", _DECISION.encode()),
            ("string subclass", _StringSubclass(_DECISION)),
            ("empty", ""),
            ("broken JSON", '{"name":'),
            ("fenced JSON", "```json\n" + _DECISION + "\n```"),
            ("concatenated objects", _DECISION + _DECISION),
            ("deep malformed nesting", "[" * 10_000),
        ):
            with self.subTest(document=label):
                turn = _Turn(response=response)
                self.assertEqual(await turn.run(), _INVALID)
                self.assertEqual(turn.events, ["grants", "count", "respond"])

    async def test_u07_rejects_invalid_envelopes_before_visibility(self) -> None:
        for envelope in (
            [{"name": "create_task", "arguments": {}}],
            1,
            {"name": "create_task"},
            {"arguments": {}},
            {"name": " \t", "arguments": {}},
            {"name": 3, "arguments": {}},
            {"name": "create_task", "arguments": None},
            {"name": "create_task", "arguments": []},
            {"name": "create_task", "arguments": json.dumps(_ARGUMENTS)},
            {"name": "unknown_tool", "arguments": {}, "handlers": {}},
            {"name": "unknown_tool", "arguments": {}, "granted_permissions": ["tasks:create"]},
        ):
            with self.subTest(envelope=envelope):
                turn = _Turn(response=json.dumps(envelope))
                self.assertEqual(await turn.run(), _INVALID)
                self.assertEqual(turn.events, ["grants", "count", "respond"])

    async def test_u08_rejects_duplicate_keys_and_nonfinite_numbers(self) -> None:
        for response in (
            '{"name":"create_task","name":"create_task","arguments":{}}',
            '{"name":"create_task","arguments":{"priority":"low","priority":"high"}}',
            r'{"name":"create_task","arguments":{"priority":"low","priorit\u0079":"high"}}',
            '{"name":"create_task","arguments":{"nested":{"value":1,"value":2}}}',
            '{"name":"create_task","arguments":{"priority":NaN}}',
            '{"name":"create_task","arguments":{"priority":Infinity}}',
            '{"name":"create_task","arguments":{"priority":-Infinity}}',
            '{"name":"create_task","arguments":{"priority":1e999}}',
        ):
            with self.subTest(response=response):
                turn = _Turn(response=response)
                self.assertEqual(await turn.run(), _INVALID)
                self.assertEqual(turn.events, ["grants", "count", "respond"])

    async def test_u09_enforces_inclusive_character_limit(self) -> None:
        for length in (65_536, 65_537):
            with self.subTest(length=length):
                turn = _Turn(response=_DECISION.ljust(length))
                if length == 65_536:
                    self.assertEqual(await turn.run(), _SUCCESS)
                    self.assertEqual(
                        turn.events, ["grants", "count", "respond", "grants", "handle"]
                    )
                else:
                    self.assertEqual(await turn.run(), _INVALID)
                    self.assertEqual(turn.events, ["grants", "count", "respond"])

    async def test_u10_uses_real_schema_for_authorized_arguments(self) -> None:
        missing_title = _ARGUMENTS.copy()
        del missing_title["title"]
        for arguments in (
            missing_title,
            dict(_ARGUMENTS, title=" " * 5),
            dict(_ARGUMENTS, priority="urgent"),
            dict(_ARGUMENTS, granted_permissions=["tasks:create"]),
        ):
            with self.subTest(arguments=arguments):
                turn = _Turn(response=json.dumps({"name": "create_task", "arguments": arguments}))
                self.assertEqual(await turn.run(), _INVALID)
                self.assertEqual(turn.events, ["grants", "count", "respond", "grants"])

    async def test_u11_returns_fixed_failure_for_binding_and_result_faults(self) -> None:
        for fault in ("missing binding", "noncallable binding", "invalid result"):
            with self.subTest(fault=fault):
                turn = _Turn()

                async def invalid_result(arguments: BaseModel) -> list[object]:
                    await turn.handle(arguments)
                    return []

                bindings = {
                    "missing binding": {},
                    "noncallable binding": {"create_task": 1},
                    "invalid result": {"create_task": invalid_result},
                }
                self.assertEqual(await turn.run(handlers=bindings[fault]), _FAILED)
                expected = ["grants", "count", "respond", "grants"]
                if fault == "invalid result":
                    expected.append("handle")
                self.assertEqual(turn.events, expected)

    async def test_u12_does_not_disclose_or_replay_handler_failures(self) -> None:
        for error in (PermissionError, KeyError, ValueError):
            with self.subTest(error=error):
                turn = _Turn()

                async def fail(arguments: BaseModel) -> dict[str, Any]:
                    await turn.handle(arguments)
                    raise error("private-handler-failure")

                self.assertEqual(await turn.run(handlers={"create_task": fail}), _FAILED)
                self.assertEqual(turn.events, ["grants", "count", "respond", "grants", "handle"])

    async def test_u13_preserves_reader_exceptions_and_handles_malformed_snapshots(self) -> None:
        for read in (1, 2):
            for fault in ("exception", "malformed snapshot"):
                with self.subTest(read=read, fault=fault):
                    turn = _Turn()
                    sentinel = ValueError("private-grant-reader-failure")
                    reads = 0

                    def read_grants() -> Any:
                        nonlocal reads
                        reads += 1
                        grants = turn.get_grants()
                        if reads != read:
                            return grants
                        if fault == "exception":
                            raise sentinel
                        return {"tasks:create"}

                    if fault == "exception":
                        with self.assertRaises(ValueError) as caught:
                            await turn.run(get_grants=read_grants)
                        self.assertIs(caught.exception, sentinel)
                    elif read == 1:
                        with self.assertRaisesRegex(TypeError, "^Invalid granted permissions$"):
                            await turn.run(get_grants=read_grants)
                    else:
                        self.assertEqual(await turn.run(get_grants=read_grants), _FAILED)

                    expected = ["grants"] if read == 1 else ["grants", "count", "respond", "grants"]
                    self.assertEqual(turn.events, expected)

    async def test_u14_propagates_the_original_responder_error(self) -> None:
        turn = _Turn()
        sentinel = ValueError("private-responder-failure")

        async def fail(request: ModelRequest) -> str:
            await turn.respond(request)
            raise sentinel

        with self.assertRaises(ValueError) as caught:
            await turn.run(respond=fail)

        self.assertIs(caught.exception, sentinel)
        self.assertEqual(turn.events, ["grants", "count", "respond"])

    async def test_u15_propagates_cancellation_in_responder_and_handler(self) -> None:
        for stage in ("responder", "handler"):
            with self.subTest(stage=stage):
                turn = _Turn()
                entered = asyncio.Event()
                release = asyncio.Event()

                async def pause_response(request: ModelRequest) -> str:
                    response = await turn.respond(request)
                    entered.set()
                    await asyncio.wait_for(release.wait(), timeout=_TIMEOUT)
                    return response

                async def pause_handler(arguments: BaseModel) -> dict[str, Any]:
                    result = await turn.handle(arguments)
                    entered.set()
                    await asyncio.wait_for(release.wait(), timeout=_TIMEOUT)
                    return result

                if stage == "responder":
                    task = asyncio.create_task(turn.run(respond=pause_response))
                else:
                    task = asyncio.create_task(turn.run(handlers={"create_task": pause_handler}))

                try:
                    await asyncio.wait_for(entered.wait(), timeout=_TIMEOUT)
                    task.cancel()
                    with self.assertRaises(asyncio.CancelledError):
                        await asyncio.wait_for(task, timeout=_TIMEOUT)
                    self.assertTrue(task.cancelled())
                    expected = ["grants", "count", "respond"]
                    if stage == "handler":
                        expected.extend(["grants", "handle"])
                    self.assertEqual(turn.events, expected)
                finally:
                    release.set()
                    if not task.done():
                        task.cancel()
                    await asyncio.wait_for(
                        asyncio.gather(task, return_exceptions=True), timeout=_TIMEOUT
                    )
                self.assertTrue(task.done())

    async def test_u16_isolates_overlapping_turns(self) -> None:
        authorized = _Turn()
        denied = _Turn(grants=frozenset())
        second_context = replace(
            _CONTEXT,
            role="planner",
            system_prompt="Plan only from the assigned facts.",
            facts=("Planning evidence from a different context.",),
        )
        entered = asyncio.Event()
        release = asyncio.Event()

        async def pause_response(request: ModelRequest) -> str:
            response = await authorized.respond(request)
            entered.set()
            await asyncio.wait_for(release.wait(), timeout=_TIMEOUT)
            return response

        task = asyncio.create_task(authorized.run(respond=pause_response))
        try:
            await asyncio.wait_for(entered.wait(), timeout=_TIMEOUT)
            denied_result = await asyncio.wait_for(denied.run(second_context), timeout=_TIMEOUT)
            self.assertEqual(denied_result, _UNAVAILABLE)
            self.assertFalse(task.done())
            self.assertEqual(authorized.events, ["grants", "count", "respond"])
            release.set()
            self.assertEqual(await asyncio.wait_for(task, timeout=_TIMEOUT), _SUCCESS)
        finally:
            release.set()
            if not task.done():
                task.cancel()
            await asyncio.wait_for(asyncio.gather(task, return_exceptions=True), timeout=_TIMEOUT)

        self.assertEqual(authorized.events, ["grants", "count", "respond", "grants", "handle"])
        self.assertEqual(denied.events, ["grants", "count", "respond"])
        (first_request,) = authorized.received
        (second_request,) = denied.received
        self.assertEqual(first_request["role"], _CONTEXT.role)
        self.assertEqual(first_request["task"]["facts"], list(_CONTEXT.facts))
        self.assertEqual([tool["name"] for tool in first_request["tools"]], ["create_task"])
        self.assertEqual(second_request["role"], second_context.role)
        self.assertEqual(second_request["task"]["facts"], list(second_context.facts))
        self.assertEqual(second_request["tools"], [])

    async def test_u17_rejects_misbound_and_noncallable_callbacks_before_work(self) -> None:
        turn = _Turn()
        for keyword in turn.keywords():
            with self.subTest(missing=keyword):
                parameters = turn.keywords()
                del parameters[keyword]
                with self.assertRaises(TypeError):
                    await run_tool_turn(_CONTEXT, **parameters)

        parameters = turn.keywords()
        reader = parameters.pop("get_grants")
        call_with_invalid_binding = cast(Callable[..., Awaitable[str]], run_tool_turn)
        with self.assertRaises(TypeError):
            await call_with_invalid_binding(_CONTEXT, reader, **parameters)
        with self.assertRaisesRegex(TypeError, "^Invalid grant reader$"):
            await turn.run(get_grants=None, respond=None)
        with self.assertRaisesRegex(TypeError, "^Invalid responder$"):
            await turn.run(respond=None)
        self.assertEqual(turn.events, [])

    async def test_u18_propagates_counter_error_after_observing_full_request(self) -> None:
        turn = _Turn()
        sentinel = RuntimeError("private-counter-failure")

        def fail(request: ModelRequest) -> int:
            turn.count(request)
            raise sentinel

        with self.assertRaises(RuntimeError) as caught:
            await turn.run(count_tokens=fail)

        self.assertIs(caught.exception, sentinel)
        self.assertEqual(turn.events, ["grants", "count"])
        (request,) = turn.counted
        spec = TOOL_REGISTRY["create_task"]
        self.assertEqual(
            request,
            {
                "system": _CONTEXT.system_prompt,
                "role": _CONTEXT.role,
                "task": {
                    "objective": _CONTEXT.objective,
                    "assignment": _CONTEXT.assignment,
                    "facts": list(_CONTEXT.facts),
                },
                "tools": [
                    {
                        "name": "create_task",
                        "description": spec.description,
                        "input_schema": spec.schema_factory(),
                    }
                ],
            },
        )
