"""Tool Dispatcher

Handles authorization, argument validation, tool execution, and result formatting.
It looks up tools in the registry, checks permissions, validates arguments using Pydantic, and executes the corresponding Python handler.
It also converts execution results into standardized success or failure responses.

Example tool call: { "name": "create_task", "arguments": { "title": "Fix login issue", "description": "Users cannot log in to the application.", "department": "engineering", "priority": "high" } }

Example internal success result: { "ok": true, "result": { "message": "Task created successfully" } }

Example public response: { "ok": true }

Only authorized tools can execute. Invalid arguments and execution errors produce predefined failure codes. Successful handler data remains internal and is hidden during serialization.
The LLM requests tools, but the application executes the actual Python handler functions."""

import json
from collections.abc import Awaitable, Callable, Mapping
from typing import Any, Literal, TypedDict

from pydantic import BaseModel, ValidationError

from moonlight.tools.tool_registry import (
    TOOL_REGISTRY,
    ToolSpec,
    permission_allows,
    validate_granted_permissions,
)

ToolHandler = Callable[[BaseModel], Awaitable[dict[str, Any]]]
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


def _resolve_authorized_tool(tool_name: str, granted_permissions: frozenset[str]) -> ToolSpec:
    if type(tool_name) is not str:
        raise TypeError("tool_name must be a string")
    spec = TOOL_REGISTRY[tool_name]

    validate_granted_permissions(granted_permissions)
    if not permission_allows(spec, granted_permissions):
        raise PermissionError("Tool permission denied")
    return spec


def _validate_arguments(spec: ToolSpec, arguments: dict[str, Any]) -> BaseModel:
    if type(arguments) is not dict:
        raise TypeError("arguments must be a dictionary")
    return spec.args_model.model_validate(arguments)


async def _invoke_handler(
    tool_name: str,
    validated_arguments: BaseModel,
    handlers: Mapping[str, ToolHandler],
) -> dict[str, Any]:
    handler = handlers.get(tool_name)
    if not callable(handler):
        raise RuntimeError("No callable handler bound for registered tool")

    return await handler(validated_arguments)


async def dispatch_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, ToolHandler],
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


def tool_failure(code: ToolErrorCode) -> ToolFailure:
    """Build a canonical failure for a trusted package-level ToolErrorCode constant."""
    return {"ok": False, "error": {"code": code, "message": _ERROR_MESSAGES[code]}}


async def dispatch_tool_result(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, ToolHandler],
    granted_permissions: frozenset[str],
) -> ToolCallResult:
    """Dispatch with fixed failure codes and internal-only success data.

    Trusted application code supplies bindings and grants separately from the
    decoded request. Cancellation and process-control signals propagate.
    """
    try:
        spec = _resolve_authorized_tool(tool_name, granted_permissions)
    except (KeyError, PermissionError):
        return tool_failure("TOOL_UNAVAILABLE")
    except TypeError:
        return tool_failure("TOOL_FAILED" if type(tool_name) is str else "TOOL_UNAVAILABLE")
    except Exception:
        return tool_failure("TOOL_FAILED")

    try:
        validated_arguments = _validate_arguments(spec, arguments)
    except ValidationError:
        return tool_failure("INVALID_ARGUMENTS")
    except TypeError:
        return tool_failure("TOOL_FAILED" if type(arguments) is dict else "INVALID_ARGUMENTS")
    except Exception:
        return tool_failure("TOOL_FAILED")

    try:
        result = await _invoke_handler(tool_name, validated_arguments, handlers)
    except Exception:
        return tool_failure("TOOL_FAILED")

    if type(result) is not dict:
        return tool_failure("TOOL_FAILED")
    return {"ok": True, "result": result}


def _has_two_plain_string_keys(value: object) -> bool:
    return type(value) is dict and len(value) == 2 and all(type(key) is str for key in value)


def serialize_tool_result(outcome: ToolCallResult) -> str:
    """Format a completed dispatch outcome supplied by trusted application code.

    Return compact JSON containing only the success status or a canonical failure.
    Successful handler fields stay internal. A malformed envelope raises
    ValueError at the formatting boundary and conveys no execution outcome.
    """
    if not _has_two_plain_string_keys(outcome) or "ok" not in outcome:
        raise ValueError("Invalid tool result")

    status = outcome["ok"]
    public_outcome: dict[str, bool] | ToolFailure
    if status is True and "result" in outcome and type(outcome["result"]) is dict:
        public_outcome = {"ok": True}
    elif status is False and "error" in outcome:
        error = outcome["error"]
        if not _has_two_plain_string_keys(error) or "code" not in error or "message" not in error:
            raise ValueError("Invalid tool result")

        code = error["code"]
        message = error["message"]
        if type(code) is not str or type(message) is not str:
            raise ValueError("Invalid tool result")

        for canonical_code, canonical_message in _ERROR_MESSAGES.items():
            if code == canonical_code and message == canonical_message:
                public_outcome = tool_failure(canonical_code)
                break
        else:
            raise ValueError("Invalid tool result")
    else:
        raise ValueError("Invalid tool result")

    return json.dumps(public_outcome, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
