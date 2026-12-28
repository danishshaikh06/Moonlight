from collections.abc import Awaitable, Callable, Mapping
from typing import Any, Literal, TypedDict

from pydantic import BaseModel, ValidationError

from moonlight.tool_registry import TOOL_REGISTRY, ToolSpec


_ToolHandler = Callable[[BaseModel], Awaitable[dict[str, Any]]]
ToolErrorCode = Literal["TOOL_UNAVAILABLE", "INVALID_ARGUMENTS", "TOOL_FAILED"]


class ToolError(TypedDict):
    code: ToolErrorCode
    message: str


class ToolSuccess(TypedDict):
    ok: Literal[True]
    result: dict[str, Any]


class ToolFailure(TypedDict):
    ok: Literal[False]
    error: ToolError


ToolCallResult = ToolSuccess | ToolFailure

_ERROR_MESSAGES: dict[ToolErrorCode, str] = {
    "TOOL_UNAVAILABLE": "Tool unavailable.",
    "INVALID_ARGUMENTS": "Invalid tool arguments.",
    "TOOL_FAILED": "Tool execution failed.",
}


def _is_permission_string(value: object) -> bool:
    return type(value) is str and value != "" and value == value.strip()


def _resolve_authorized_tool(tool_name: str, granted_permissions: frozenset[str]) -> ToolSpec:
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
    return spec


def _validate_arguments(spec: ToolSpec, arguments: dict[str, Any]) -> BaseModel:
    if type(arguments) is not dict:
        raise TypeError("arguments must be a dictionary")
    return spec.args_model.model_validate(arguments)


async def _invoke_handler(
    tool_name: str,
    validated_arguments: BaseModel,
    handlers: Mapping[str, _ToolHandler],
) -> dict[str, Any]:
    handler = handlers.get(tool_name)
    if not callable(handler):
        raise RuntimeError("No callable handler bound for registered tool")

    return await handler(validated_arguments)


async def dispatch_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, _ToolHandler],
    granted_permissions: frozenset[str],
) -> dict[str, Any]:
    """Authorize and dispatch decoded arguments using trusted application inputs.

    The application supplies handler bindings and a fresh snapshot of effective
    permissions separately from tool arguments. Handler data stays internal.
    Original errors and cancellation propagate to the caller.
    """
    spec = _resolve_authorized_tool(tool_name, granted_permissions)
    validated_arguments = _validate_arguments(spec, arguments)
    return await _invoke_handler(tool_name, validated_arguments, handlers)


def _failure(code: ToolErrorCode) -> ToolFailure:
    return {"ok": False, "error": {"code": code, "message": _ERROR_MESSAGES[code]}}


async def dispatch_tool_result(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, _ToolHandler],
    granted_permissions: frozenset[str],
) -> ToolCallResult:
    """Dispatch with fixed failure codes and internal-only success data.

    Trusted application code supplies bindings and grants separately from the
    decoded request. Cancellation and process-control signals propagate.
    """
    try:
        spec = _resolve_authorized_tool(tool_name, granted_permissions)
    except (KeyError, PermissionError):
        return _failure("TOOL_UNAVAILABLE")
    except TypeError:
        return _failure("TOOL_FAILED" if type(tool_name) is str else "TOOL_UNAVAILABLE")
    except Exception:
        return _failure("TOOL_FAILED")

    try:
        validated_arguments = _validate_arguments(spec, arguments)
    except ValidationError:
        return _failure("INVALID_ARGUMENTS")
    except TypeError:
        return _failure("TOOL_FAILED" if type(arguments) is dict else "INVALID_ARGUMENTS")
    except Exception:
        return _failure("TOOL_FAILED")

    try:
        result = await _invoke_handler(tool_name, validated_arguments, handlers)
    except Exception:
        return _failure("TOOL_FAILED")

    if type(result) is not dict:
        return _failure("TOOL_FAILED")
    return {"ok": True, "result": result}
