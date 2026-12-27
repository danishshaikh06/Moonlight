from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from pydantic import BaseModel

from moonlight.tool_registry import TOOL_REGISTRY


_ToolHandler = Callable[[BaseModel], Awaitable[dict[str, Any]]]


async def dispatch_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, _ToolHandler],
) -> dict[str, Any]:
    """Dispatch decoded arguments to a handler bound by trusted application code.

    Errors and cancellation propagate to the internal caller. Authorization
    must be enforced by the application before operational use.
    """
    if type(tool_name) is not str:
        raise TypeError("tool_name must be a string")
    spec = TOOL_REGISTRY[tool_name]

    if type(arguments) is not dict:
        raise TypeError("arguments must be a dictionary")
    validated_arguments = spec.args_model.model_validate(arguments)

    handler = handlers.get(tool_name)
    if not callable(handler):
        raise RuntimeError("No callable handler bound for registered tool")

    return await handler(validated_arguments)
