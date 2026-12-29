import json
import traceback
import unittest
from collections.abc import Callable, MutableMapping
from copy import copy
from typing import Any, cast

from pydantic import BaseModel

from moonlight.agents.agent_permissions import AGENT_PERMISSIONS, get_effective_permissions
from moonlight.agents.agent_registry import AGENT_REGISTRY, resolve_agent
from moonlight.protocol.model_request import (
    AgentContext,
    ModelRequest,
    ToolDefinition,
    build_model_request,
)
from moonlight.runtime.tool_turn import run_tool_turn
from moonlight.tools.schemas import CreateTaskArgs
from moonlight.tools.tool_registry import TOOL_REGISTRY

_PLANNER = "planning.planner"
_REVIEWER = "quality.reviewer"
_CREATE = frozenset({"tasks:create"})
_EMPTY: frozenset[str] = frozenset()
_SUCCESS = '{"ok":true}'
_UNAVAILABLE = '{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}'
_PRIVATE_MARKER = "private-handler-fixture"
_ARGUMENTS = {
    "title": "Review change",
    "description": "Review the proposed change for correctness.",
    "department": "quality",
    "priority": "normal",
}


class _StringSubclass(str):
    pass


class _FrozenSetSubclass(frozenset[str]):
    pass


def _context_for(agent_id: str) -> AgentContext:
    definition = resolve_agent(agent_id)
    return AgentContext(
        project_id="private-project-id",
        task_id="private-task-id",
        agent_id=definition.agent_id,
        role=definition.role,
        system_prompt=definition.system_prompt,
        objective="Review the change",
        assignment="Propose a follow-up task",
        facts=(),
    )


def _count_tokens(_request: ModelRequest) -> int:
    return 50


class _Turn:
    def __init__(
        self,
        agent_id: str,
        allowed_permissions: frozenset[str],
        *,
        replacement: frozenset[str] | set[str] | None = None,
    ) -> None:
        self.context = _context_for(agent_id)
        self.allowed_permissions: Any = allowed_permissions
        self.replacement = replacement
        self.reads: list[frozenset[str] | set[str]] = []
        self.effective: list[frozenset[str]] = []
        self.requests: list[ModelRequest] = []
        self.handler_calls: list[BaseModel] = []

    def get_grants(self) -> frozenset[str]:
        allowed_permissions = self.allowed_permissions
        self.reads.append(allowed_permissions)
        effective = get_effective_permissions(
            self.context.agent_id, allowed_permissions=allowed_permissions
        )
        self.effective.append(effective)
        return effective

    async def respond(self, request: ModelRequest) -> str:
        self.requests.append(request)
        if self.replacement is not None:
            self.allowed_permissions = self.replacement
        return json.dumps({"name": "create_task", "arguments": _ARGUMENTS})

    async def handle(self, arguments: BaseModel) -> dict[str, Any]:
        self.handler_calls.append(arguments)
        return {"note": _PRIVATE_MARKER}

    async def run(self) -> str:
        return await run_tool_turn(
            self.context,
            get_grants=self.get_grants,
            handlers={"create_task": self.handle},
            context_window_tokens=100,
            reserved_output_tokens=20,
            count_tokens=_count_tokens,
            respond=self.respond,
        )


class AgentPermissionTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.original_policy = dict(AGENT_PERMISSIONS)

    def tearDown(self) -> None:
        self.assertEqual(dict(AGENT_PERMISSIONS), self.original_policy)
        for agent_id, ceiling in self.original_policy.items():
            self.assertIs(AGENT_PERMISSIONS[agent_id], ceiling)

    def _assert_effective(
        self, agent_id: str, allowed_permissions: frozenset[str], expected: frozenset[str]
    ) -> None:
        original_members = set(allowed_permissions)
        result = get_effective_permissions(agent_id, allowed_permissions=allowed_permissions)
        self.assertIs(type(result), frozenset)
        self.assertEqual(result, expected)
        self.assertEqual(allowed_permissions, original_members)

    def test_g01_uses_the_two_exact_policy_ceilings(self) -> None:
        self.assertEqual(set(AGENT_PERMISSIONS), {_PLANNER, _REVIEWER})
        self.assertEqual(set(AGENT_PERMISSIONS), set(AGENT_REGISTRY))
        self.assertEqual(TOOL_REGISTRY["create_task"].required_permission, "tasks:create")
        for agent_id, expected in ((_PLANNER, _CREATE), (_REVIEWER, _EMPTY)):
            with self.subTest(agent_id=agent_id):
                self.assertEqual(resolve_agent(agent_id).agent_id, agent_id)
                ceiling = AGENT_PERMISSIONS[agent_id]
                self.assertIs(type(ceiling), frozenset)
                self.assertTrue(all(type(permission) is str for permission in ceiling))
                self.assertEqual(ceiling, expected)

    def test_g02_policy_map_and_values_are_read_only(self) -> None:
        policy = cast(MutableMapping[str, frozenset[str]], AGENT_PERMISSIONS)
        with self.assertRaises(TypeError) as caught:
            policy["fixture.agent"] = _CREATE
        self.assertIs(type(caught.exception), TypeError)
        with self.assertRaises(TypeError) as caught:
            policy[_REVIEWER] = _CREATE
        self.assertIs(type(caught.exception), TypeError)
        with self.assertRaises(TypeError) as caught:
            del policy[_PLANNER]
        self.assertIs(type(caught.exception), TypeError)
        with self.assertRaises(AttributeError) as missing:
            cast(set[str], policy[_REVIEWER]).add("tasks:create")
        self.assertIs(type(missing.exception), AttributeError)

    def test_g03_intersects_exact_and_extra_assignment_permissions(self) -> None:
        for allowed in (_CREATE, frozenset({"tasks:create", "tasks:delete", "projects:view"})):
            with self.subTest(allowed=allowed):
                self._assert_effective(_PLANNER, allowed, _CREATE)

    def test_g04_does_not_imply_permissions_from_other_tokens(self) -> None:
        for allowed in (
            _EMPTY,
            frozenset({"tasks:delete"}),
            frozenset({"*"}),
            frozenset({"tasks:*"}),
            frozenset({"tasks"}),
            frozenset({"create"}),
            frozenset({"Tasks:Create"}),
            frozenset({"admin"}),
        ):
            with self.subTest(allowed=allowed):
                self._assert_effective(_PLANNER, allowed, _EMPTY)

    def test_g05_reviewer_cannot_inherit_tool_authority(self) -> None:
        for allowed in (_EMPTY, _CREATE, frozenset({"tasks:create", "tasks:delete", "*", "admin"})):
            with self.subTest(allowed=allowed):
                self._assert_effective(_REVIEWER, allowed, _EMPTY)

    def test_g06_resolves_identity_before_validating_the_snapshot(self) -> None:
        private_id = "private-unknown-agent"
        for agent_id, allowed, error, message in (
            (None, _CREATE, TypeError, "Invalid agent ID"),
            (True, _CREATE, TypeError, "Invalid agent ID"),
            (_StringSubclass(_PLANNER), _CREATE, TypeError, "Invalid agent ID"),
            ("", _CREATE, ValueError, "Invalid agent ID"),
            (" \t", _CREATE, ValueError, "Invalid agent ID"),
            (" planning.planner ", _CREATE, ValueError, "Invalid agent ID"),
            ("planner", _CREATE, KeyError, "Unknown agent"),
            (private_id, _CREATE, KeyError, "Unknown agent"),
            (private_id, None, KeyError, "Unknown agent"),
        ):
            with self.subTest(agent_id=agent_id, allowed=allowed):
                with self.assertRaises(error) as caught:
                    get_effective_permissions(
                        cast(str, agent_id), allowed_permissions=cast(frozenset[str], allowed)
                    )
                self.assertIs(type(caught.exception), error)
                self.assertEqual(caught.exception.args, (message,))
                self.assertNotIn(private_id, "".join(traceback.format_exception(caught.exception)))

    def test_g07_requires_keyword_snapshot_and_plain_frozenset(self) -> None:
        call_with_invalid_binding = cast(Callable[..., frozenset[str]], get_effective_permissions)
        for args, kwargs in (
            ((_PLANNER,), {}),
            ((_PLANNER, _CREATE), {}),
            ((_PLANNER,), {"grants": _CREATE, "allowed_permissions": _CREATE}),
            ((), {"allowed_permissions": _CREATE}),
        ):
            with self.subTest(args=args, kwargs=kwargs):
                with self.assertRaises(TypeError) as caught:
                    call_with_invalid_binding(*args, **kwargs)
                self.assertIs(type(caught.exception), TypeError)

        for allowed in (
            None,
            "tasks:create",
            ["tasks:create"],
            {"tasks:create"},
            {"tasks:create": True},
            _FrozenSetSubclass(_CREATE),
        ):
            with self.subTest(allowed=allowed):
                original = copy(allowed)
                with self.assertRaises(TypeError) as caught:
                    get_effective_permissions(
                        _PLANNER, allowed_permissions=cast(frozenset[str], allowed)
                    )
                self.assertIs(type(caught.exception), TypeError)
                self.assertEqual(caught.exception.args, ("Invalid granted permissions",))
                self.assertEqual(allowed, original)

    def test_g08_rejects_bad_members_even_for_an_empty_policy(self) -> None:
        for agent_id in (_PLANNER, _REVIEWER):
            for invalid in (42, None, " ", " tasks:delete ", _StringSubclass("private-token")):
                with self.subTest(agent_id=agent_id, invalid=invalid):
                    allowed = frozenset({"tasks:create", invalid})
                    original = set(allowed)
                    with self.assertRaises(TypeError) as caught:
                        get_effective_permissions(
                            agent_id, allowed_permissions=cast(frozenset[str], allowed)
                        )
                    self.assertIs(type(caught.exception), TypeError)
                    self.assertEqual(caught.exception.args, ("Invalid granted permissions",))
                    self.assertEqual(allowed, original)

    def test_g09_keeps_interleaved_permission_snapshots_independent(self) -> None:
        assignment = frozenset({"tasks:create", "tasks:delete"})
        first = get_effective_permissions(_PLANNER, allowed_permissions=assignment)
        self.assertIs(type(first), frozenset)
        self.assertEqual(first, _CREATE)
        self._assert_effective(_REVIEWER, assignment, _EMPTY)
        self._assert_effective(_PLANNER, _EMPTY, _EMPTY)
        self._assert_effective(_PLANNER, assignment, _CREATE)
        self.assertEqual(first, _CREATE)
        self.assertEqual(assignment, frozenset({"tasks:create", "tasks:delete"}))

    def test_g10_projects_tools_from_the_same_assignment_for_both_agents(self) -> None:
        spec = TOOL_REGISTRY["create_task"]
        planner_tools: list[ToolDefinition] = [
            {
                "name": "create_task",
                "description": spec.description,
                "input_schema": spec.schema_factory(),
            },
        ]
        for agent_id, expected_tools in ((_PLANNER, planner_tools), (_REVIEWER, [])):
            with self.subTest(agent_id=agent_id):
                context = _context_for(agent_id)
                effective = get_effective_permissions(agent_id, allowed_permissions=_CREATE)
                request = build_model_request(
                    context,
                    granted_permissions=effective,
                    context_window_tokens=100,
                    reserved_output_tokens=20,
                    count_tokens=_count_tokens,
                )
                self.assertEqual(
                    request,
                    {
                        "system": context.system_prompt,
                        "role": context.role,
                        "task": {
                            "objective": context.objective,
                            "assignment": context.assignment,
                            "facts": [],
                        },
                        "tools": expected_tools,
                    },
                )

    async def test_g11_executes_an_authorized_turn_and_returns_status_only(self) -> None:
        turn = _Turn(_PLANNER, _CREATE)
        result = await turn.run()

        self.assertEqual(result, _SUCCESS)
        self.assertNotIn(_PRIVATE_MARKER, result)
        self.assertEqual(turn.reads, [_CREATE, _CREATE])
        self.assertEqual(turn.effective, [_CREATE, _CREATE])
        (request,) = turn.requests
        self.assertEqual([tool["name"] for tool in request["tools"]], ["create_task"])
        (arguments,) = turn.handler_calls
        self.assertIs(type(arguments), CreateTaskArgs)
        self.assertEqual(arguments.model_dump(), _ARGUMENTS)

    async def test_g12_recomputes_after_revocation_before_dispatch(self) -> None:
        turn = _Turn(_PLANNER, _CREATE, replacement=_EMPTY)
        result = await turn.run()

        self.assertEqual(result, _UNAVAILABLE)
        self.assertNotIn(_PRIVATE_MARKER, result)
        self.assertEqual(turn.reads, [_CREATE, _EMPTY])
        self.assertEqual(turn.effective, [_CREATE, _EMPTY])
        (request,) = turn.requests
        self.assertEqual([tool["name"] for tool in request["tools"]], ["create_task"])
        self.assertEqual(turn.handler_calls, [])

    async def test_g13_keeps_hidden_tools_unavailable_after_the_offer(self) -> None:
        for agent_id, initial, replacement in (
            (_REVIEWER, _CREATE, None),
            (_PLANNER, _EMPTY, _CREATE),
        ):
            with self.subTest(agent_id=agent_id):
                turn = _Turn(agent_id, initial, replacement=replacement)
                result = await turn.run()

                self.assertEqual(result, _UNAVAILABLE)
                self.assertNotIn(_PRIVATE_MARKER, result)
                self.assertEqual(turn.reads, [initial])
                self.assertEqual(turn.effective, [_EMPTY])
                (request,) = turn.requests
                self.assertEqual(request["tools"], [])
                self.assertEqual(turn.allowed_permissions, _CREATE)
                self.assertEqual(turn.handler_calls, [])

    async def test_g14_propagates_validation_error_on_a_malformed_refresh(self) -> None:
        replacement = {"tasks:create", "private-refresh-token"}
        turn = _Turn(_PLANNER, _CREATE, replacement=replacement)
        with self.assertRaises(TypeError) as caught:
            await turn.run()

        self.assertIs(type(caught.exception), TypeError)
        self.assertEqual(caught.exception.args, ("Invalid granted permissions",))
        self.assertEqual(turn.reads, [_CREATE, replacement])
        self.assertIs(turn.reads[1], replacement)
        self.assertEqual(replacement, {"tasks:create", "private-refresh-token"})
        self.assertEqual(turn.effective, [_CREATE])
        (request,) = turn.requests
        self.assertEqual([tool["name"] for tool in request["tools"]], ["create_task"])
        self.assertEqual(turn.handler_calls, [])
