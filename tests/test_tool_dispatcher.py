import asyncio
import json
import unittest
from typing import Any

from pydantic import BaseModel, ValidationError

from moonlight.schemas import CreateTaskArgs
from moonlight.tool_dispatcher import dispatch_tool
from moonlight.tool_registry import TOOL_REGISTRY


VALID_PAYLOAD = {
    "title": "Implement JWT",
    "description": "Reject expired tokens on protected routes.",
    "department": "engineering",
    "priority": "normal",
}
WAIT_TIMEOUT = 5


class RecordingHandler:
    def __init__(self, result: dict[str, Any]) -> None:
        self.calls: list[BaseModel] = []
        self.result = result

    async def __call__(self, arguments: BaseModel) -> dict[str, Any]:
        self.calls.append(arguments)
        return self.result


class ToolDispatcherTests(unittest.IsolatedAsyncioTestCase):
    async def assert_validation_rejection(
        self, payload: dict[str, Any], expected_errors: list[tuple[tuple[str, ...], str]]
    ) -> None:
        recorder = RecordingHandler({})
        with self.assertRaises(ValidationError) as caught:
            await dispatch_tool("create_task", payload, handlers={"create_task": recorder})
        errors = caught.exception.errors(include_input=False)
        self.assertCountEqual(
            [(error["loc"], error["type"]) for error in errors], expected_errors
        )
        self.assertEqual(recorder.calls, [])

    async def test_d01_dispatches_to_the_exact_handler_once(self) -> None:
        recorder = RecordingHandler({"source": "offline recorder"})
        unrelated = RecordingHandler({})
        result = await dispatch_tool(
            "create_task",
            VALID_PAYLOAD.copy(),
            handlers={"create_task": recorder, "unrelated": unrelated},
        )
        self.assertEqual(len(recorder.calls), 1)
        self.assertIsInstance(recorder.calls[0], CreateTaskArgs)
        self.assertEqual(recorder.calls[0].model_dump(), VALID_PAYLOAD)
        self.assertEqual(unrelated.calls, [])
        self.assertIs(result, recorder.result)

    async def test_d02_preserves_text_input_and_empty_result_identity(self) -> None:
        payload = dict(
            VALID_PAYLOAD,
            title=" Dé🙂 ",
            description="  First line.\nSecond line.  ",
        )
        original = payload.copy()
        self.assertEqual(len(original["title"]), 5)
        recorder = RecordingHandler({})
        result = await dispatch_tool("create_task", payload, handlers={"create_task": recorder})
        self.assertEqual(len(recorder.calls), 1)
        self.assertEqual(recorder.calls[0].model_dump(), original)
        self.assertEqual(payload, original)
        self.assertIs(result, recorder.result)

    async def test_d03_rejects_missing_inputs(self) -> None:
        missing_title = VALID_PAYLOAD.copy()
        del missing_title["title"]
        with self.subTest(payload="missing title"):
            await self.assert_validation_rejection(missing_title, [(("title",), "missing")])
        with self.subTest(payload="empty"):
            await self.assert_validation_rejection(
                {}, [((field,), "missing") for field in VALID_PAYLOAD]
            )

    async def test_d04_checks_inclusive_text_boundaries(self) -> None:
        cases = (
            ("title", 4, "string_too_short"),
            ("title", 5, None),
            ("title", 120, None),
            ("title", 121, "string_too_long"),
            ("description", 19, "string_too_short"),
            ("description", 20, None),
            ("description", 4000, None),
            ("description", 4001, "string_too_long"),
        )
        for field, length, error_type in cases:
            with self.subTest(field=field, length=length):
                payload = {**VALID_PAYLOAD, field: "x" * length}
                if error_type is not None:
                    await self.assert_validation_rejection(payload, [((field,), error_type)])
                    continue
                recorder = RecordingHandler({})
                await dispatch_tool("create_task", payload, handlers={"create_task": recorder})
                self.assertEqual(len(recorder.calls), 1)
                self.assertEqual(recorder.calls[0].model_dump(), payload)

    async def test_d05_rejects_blank_text_within_length_bounds(self) -> None:
        for field, value in (("title", " " * 5), ("description", "\t" * 20)):
            with self.subTest(field=field):
                await self.assert_validation_rejection(
                    {**VALID_PAYLOAD, field: value}, [((field,), "value_error")]
                )

    async def test_d06_preserves_strict_field_validation(self) -> None:
        cases = (
            ("title", b"Implement JWT", "string_type"),
            ("description", None, "string_type"),
            ("department", "Engineering", "literal_error"),
            ("priority", "urgent", "literal_error"),
        )
        for field, value, error_type in cases:
            with self.subTest(field=field):
                await self.assert_validation_rejection(
                    {**VALID_PAYLOAD, field: value}, [((field,), error_type)]
                )

    async def test_d07_rejects_forged_control_fields(self) -> None:
        cases = (
            ("actor_id", "someone"),
            ("permissions", ["tasks:create"]),
            ("handlers", {"create_task": "replacement"}),
            ("tool_name", "create_task"),
        )
        for field, value in cases:
            with self.subTest(field=field):
                await self.assert_validation_rejection(
                    {**VALID_PAYLOAD, field: value}, [((field,), "extra_forbidden")]
                )

    async def test_d08_requires_a_plain_argument_dictionary(self) -> None:
        class DictSubclass(dict):
            pass

        invalid_arguments = (
            None,
            [],
            json.dumps(VALID_PAYLOAD),
            CreateTaskArgs.model_validate(VALID_PAYLOAD.copy()),
            DictSubclass(VALID_PAYLOAD),
        )
        for arguments in invalid_arguments:
            with self.subTest(container=type(arguments).__name__):
                recorder = RecordingHandler({})
                with self.assertRaises(TypeError) as caught:
                    await dispatch_tool(
                        "create_task", arguments, handlers={"create_task": recorder}
                    )
                self.assertEqual(str(caught.exception), "arguments must be a dictionary")
                self.assertEqual(recorder.calls, [])

    async def test_d09_requires_a_plain_tool_name_string(self) -> None:
        class StrSubclass(str):
            pass

        for name in (None, 1, [], StrSubclass("create_task")):
            with self.subTest(name_type=type(name).__name__):
                recorder = RecordingHandler({})
                with self.assertRaises(TypeError) as caught:
                    await dispatch_tool(
                        name, VALID_PAYLOAD.copy(), handlers={"create_task": recorder}
                    )
                self.assertEqual(str(caught.exception), "tool_name must be a string")
                self.assertEqual(recorder.calls, [])

    async def test_d10_registry_lookup_precedes_validation_and_binding(self) -> None:
        for name in ("unknown", "", "CREATE_TASK", "create_task "):
            for payload in (VALID_PAYLOAD.copy(), {}):
                with self.subTest(name=name, valid_arguments=bool(payload)):
                    registered = RecordingHandler({})
                    injected = RecordingHandler({})
                    with self.assertRaises(KeyError) as caught:
                        await dispatch_tool(
                            name, payload, handlers={"create_task": registered, name: injected}
                        )
                    self.assertEqual(caught.exception.args, (name,))
                    self.assertEqual(registered.calls, [])
                    self.assertEqual(injected.calls, [])

    async def test_d11_invalid_bindings_fail_after_validation(self) -> None:
        unrelated = RecordingHandler({})
        cases = (
            ("empty", {}),
            ("unrelated only", {"unrelated": unrelated}),
            ("null", {"create_task": None}),
            ("non-callable", {"create_task": "invalid handler"}),
        )
        for binding, handlers in cases:
            with self.subTest(binding=binding):
                with self.assertRaises(RuntimeError) as caught:
                    await dispatch_tool("create_task", VALID_PAYLOAD.copy(), handlers=handlers)
                self.assertEqual(
                    str(caught.exception), "No callable handler bound for registered tool"
                )
                self.assertEqual(unrelated.calls, [])

        with self.assertRaises(ValidationError) as caught:
            await dispatch_tool("create_task", {}, handlers={})
        errors = caught.exception.errors(include_input=False)
        self.assertCountEqual(
            [(error["loc"], error["type"]) for error in errors],
            [((field,), "missing") for field in VALID_PAYLOAD],
        )
        self.assertEqual(unrelated.calls, [])

    async def test_d12_propagates_the_original_handler_exception_once(self) -> None:
        with self.assertRaises(ValidationError) as invalid:
            CreateTaskArgs.model_validate(dict(VALID_PAYLOAD, title=" " * 5))

        for failure in (RuntimeError("handler failed"), KeyError("handler"), invalid.exception):
            with self.subTest(error_type=type(failure).__name__):
                calls: list[BaseModel] = []

                async def failing_handler(arguments: BaseModel) -> dict[str, Any]:
                    calls.append(arguments)
                    raise failure

                with self.assertRaises(type(failure)) as caught:
                    await dispatch_tool(
                        "create_task",
                        VALID_PAYLOAD.copy(),
                        handlers={"create_task": failing_handler},
                    )
                self.assertIs(caught.exception, failure)
                self.assertEqual(len(calls), 1)

    async def test_d13_propagates_cancellation_after_handler_entry(self) -> None:
        entered = asyncio.Event()
        release = asyncio.Event()
        recorder = RecordingHandler({})

        async def waiting_handler(arguments: BaseModel) -> dict[str, Any]:
            result = await recorder(arguments)
            entered.set()
            await release.wait()
            return result

        task = asyncio.create_task(
            dispatch_tool(
                "create_task", VALID_PAYLOAD.copy(), handlers={"create_task": waiting_handler}
            )
        )
        try:
            await asyncio.wait_for(entered.wait(), timeout=WAIT_TIMEOUT)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await asyncio.wait_for(task, timeout=WAIT_TIMEOUT)
            self.assertEqual(len(recorder.calls), 1)
        finally:
            release.set()
            if not task.done():
                task.cancel()
            await asyncio.wait_for(
                asyncio.gather(task, return_exceptions=True), timeout=WAIT_TIMEOUT
            )

    async def test_d14_overlapping_dispatches_keep_their_bindings_independent(self) -> None:
        original_registry = dict(TOOL_REGISTRY)
        release = asyncio.Event()
        left_entered = asyncio.Event()
        right_entered = asyncio.Event()
        left = RecordingHandler({"source": "left"})
        right = RecordingHandler({"source": "right"})
        left_payload = dict(VALID_PAYLOAD, title="Review left proposal")
        right_payload = dict(VALID_PAYLOAD, title="Review right proposal")

        async def left_handler(arguments: BaseModel) -> dict[str, Any]:
            result = await left(arguments)
            left_entered.set()
            await release.wait()
            return result

        async def right_handler(arguments: BaseModel) -> dict[str, Any]:
            result = await right(arguments)
            right_entered.set()
            await release.wait()
            return result

        left_task = asyncio.create_task(
            dispatch_tool("create_task", left_payload, handlers={"create_task": left_handler})
        )
        right_task = asyncio.create_task(
            dispatch_tool("create_task", right_payload, handlers={"create_task": right_handler})
        )
        try:
            await asyncio.wait_for(left_entered.wait(), timeout=WAIT_TIMEOUT)
            await asyncio.wait_for(right_entered.wait(), timeout=WAIT_TIMEOUT)
            release.set()
            left_result, right_result = await asyncio.wait_for(
                asyncio.gather(left_task, right_task), timeout=WAIT_TIMEOUT
            )
            self.assertEqual([model.model_dump() for model in left.calls], [left_payload])
            self.assertEqual([model.model_dump() for model in right.calls], [right_payload])
            self.assertIs(left_result, left.result)
            self.assertIs(right_result, right.result)
            self.assertEqual(dict(TOOL_REGISTRY), original_registry)
            self.assertIs(TOOL_REGISTRY["create_task"], original_registry["create_task"])
        finally:
            release.set()
            for task in (left_task, right_task):
                if not task.done():
                    task.cancel()
            await asyncio.wait_for(
                asyncio.gather(left_task, right_task, return_exceptions=True), timeout=WAIT_TIMEOUT
            )

    async def test_d15_requires_trusted_bindings_by_keyword(self) -> None:
        recorder = RecordingHandler({})
        with self.subTest(binding="omitted"):
            with self.assertRaises(TypeError):
                await dispatch_tool("create_task", VALID_PAYLOAD.copy())
        with self.subTest(binding="positional"):
            with self.assertRaises(TypeError):
                await dispatch_tool("create_task", VALID_PAYLOAD.copy(), {"create_task": recorder})
        self.assertEqual(recorder.calls, [])
