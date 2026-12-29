import json
from collections.abc import Awaitable, Callable, Mapping
from math import isfinite
from typing import Any, NoReturn

from moonlight.model_request import AgentContext, ModelRequest, build_model_request
from moonlight.tool_dispatcher import (
    ToolCallResult,
    ToolHandler,
    dispatch_tool_result,
    serialize_tool_result,
    tool_failure,
)


MAX_DECISION_CHARS = 65_536


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    if len({key for key, _ in pairs}) != len(pairs):
        raise ValueError("Repeated decision key")
    return dict(pairs)


def _reject_constant(_value: str) -> NoReturn:
    raise ValueError("Invalid decision number")


def _finite_float(value: str) -> float:
    number = float(value)
    if not isfinite(number):
        raise ValueError("Invalid decision number")
    return number


def _decode_decision(response: str) -> tuple[str, dict[str, Any]]:
    if type(response) is not str or len(response) > MAX_DECISION_CHARS:
        raise ValueError("Invalid tool decision")

    decision = json.loads(
        response,
        object_pairs_hook=_unique_object,
        parse_constant=_reject_constant,
        parse_float=_finite_float,
    )
    if type(decision) is not dict or decision.keys() != {"name", "arguments"}:
        raise ValueError("Invalid tool decision")
    name = decision["name"]
    arguments = decision["arguments"]
    if type(name) is not str or not name.strip() or type(arguments) is not dict:
        raise ValueError("Invalid tool decision")
    return name, arguments


def _require_callable(value: object, error: str) -> None:
    """Raise TypeError with a fixed message if value is not callable."""
    if not callable(value):
        raise TypeError(error)

async def run_tool_turn(
    context: AgentContext,
    *,
    get_grants: Callable[[], frozenset[str]],
    handlers: Mapping[str, ToolHandler],
    context_window_tokens: int,
    reserved_output_tokens: int,
    count_tokens: Callable[[ModelRequest], int],
    respond: Callable[[ModelRequest], Awaitable[str]],
) -> str:
    """Process one offline JSON decision and return a public tool outcome.

    Trusted application callbacks supply grants and count the request. The
    async fixture sees only the budgeted request and returns untrusted JSON
    with a tool name and arguments. Dispatch checks current grants for an
    originally advertised name and can invoke at most one handler.

    Decode failures become fixed argument errors. Callback and serializer
    errors and cancellation propagate. The turn never retries a call.
    """    
    _require_callable(get_grants, "Invalid grant reader")
    _require_callable(respond, "Invalid responder")

    request = build_model_request(
        context,
        granted_permissions=get_grants(),
        context_window_tokens=context_window_tokens,
        reserved_output_tokens=reserved_output_tokens,
        count_tokens=count_tokens,
    )
    # The fixture can mutate the request after it has seen the original offer.
    advertised_names = frozenset(tool["name"] for tool in request["tools"])

    response = await respond(request)
    outcome: ToolCallResult
    try:
        name, arguments = _decode_decision(response)
    except (ValueError, RecursionError):
        outcome = tool_failure("INVALID_ARGUMENTS")
    else:
        if name not in advertised_names:
            outcome = tool_failure("TOOL_UNAVAILABLE")
        else:
            outcome = await dispatch_tool_result(
                name, arguments, handlers=handlers, granted_permissions=get_grants()
            )

    return serialize_tool_result(outcome)
