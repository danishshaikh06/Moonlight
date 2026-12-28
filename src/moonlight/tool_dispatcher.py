from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from pydantic import BaseModel

from moonlight.tool_registry import TOOL_REGISTRY


_ToolHandler = Callable[[BaseModel], Awaitable[dict[str, Any]]]


def _is_permission_string(value: object) -> bool:
    return type(value) is str and value != "" and value == value.strip()


async def dispatch_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, _ToolHandler],
    granted_permissions: frozenset[str],
) -> dict[str, Any]:
    """Authorize and dispatch decoded arguments using trusted application inputs.

    The application supplies handler bindings and a fresh snapshot of effective
    permissions separately from tool arguments. Errors and cancellation
    propagate to the internal caller.
    """
    if type(tool_name) is not str:
        raise TypeError("tool_name must be a string")
    spec = TOOL_REGISTRY[tool_name]

    if type(granted_permissions) is not frozenset or any(
        not _is_permission_string(permission) for permission in granted_permissions
    ):
        raise TypeError("Invalid granted permissions")

    required_permission = spec.required_permission
    if not _is_permission_string(required_permission):
        raise RuntimeError("Invalid tool permission configuration")
    if required_permission not in granted_permissions:
        raise PermissionError("Tool permission denied")

    if type(arguments) is not dict:
        raise TypeError("arguments must be a dictionary")
    validated_arguments = spec.args_model.model_validate(arguments)

    handler = handlers.get(tool_name)
    if not callable(handler):
        raise RuntimeError("No callable handler bound for registered tool")

    return await handler(validated_arguments)
