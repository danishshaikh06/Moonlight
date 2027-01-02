"""Agent Decision Schema

Defines and validates the different types of decisions the LLM can return during agent execution.

Three decision types are supported:
ToolDecision: Proposes a tool call.
FinalDecision: Proposes the final answer.
BlockedDecision: Reports an obstacle preventing progress.

Example tool decision: { "kind": "tool", "name": "create_task", "arguments": { "title": "Fix login issue" } }

Example final decision: { "kind": "final", "answer": "The task has been completed." }

Example blocked decision: { "kind": "blocked", "reason": "Missing project information." }

The parse_agent_decision() function decodes and validates the LLM response using the appropriate Pydantic model.
The agent loop uses these decisions to determine what happens next.
Important: This module validates the decision structure only. It does not authorize or execute tool calls."""

from typing import TYPE_CHECKING, Annotated, Any, Literal, cast

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, TypeAdapter

from moonlight.protocol.decision_json import decode_decision_object

if TYPE_CHECKING:
    from typing_extensions import TypeForm


def _reject_blank(value: str) -> str:
    if not value.strip():
        raise ValueError("Decision text must contain a non-whitespace character")
    return value


_NonblankText = Annotated[str, Field(min_length=1), AfterValidator(_reject_blank)]


class ToolDecision(BaseModel):
    """A proposed tool call awaiting application authorization and validation."""

    model_config = ConfigDict(strict=True, extra="forbid")

    kind: Literal["tool"]
    name: _NonblankText
    arguments: dict[str, Any]


class FinalDecision(BaseModel):
    """A proposed final answer for the application to review."""

    model_config = ConfigDict(strict=True, extra="forbid")

    kind: Literal["final"]
    answer: _NonblankText


class BlockedDecision(BaseModel):
    """A proposed report of an obstacle to the assignment."""

    model_config = ConfigDict(strict=True, extra="forbid")

    kind: Literal["blocked"]
    reason: _NonblankText


AgentDecision = Annotated[
    ToolDecision | FinalDecision | BlockedDecision, Field(discriminator="kind")
]
# The alias is a valid type form even when the editor treats it as an Annotated object.
_DECISION_ADAPTER: TypeAdapter[AgentDecision] = TypeAdapter(
    cast("TypeForm[AgentDecision]", AgentDecision)
)


def parse_agent_decision(response: str) -> AgentDecision:
    """Parse one tagged proposal without authorizing it or acting on its contents.

    Invalid replies raise ValueError with a fixed message.
    """
    try:
        decision = decode_decision_object(response)
        return _DECISION_ADAPTER.validate_python(decision, strict=True)
    except (ValueError, RecursionError):
        raise ValueError("Invalid agent decision") from None


def agent_decision_json_schema() -> dict[str, Any]:
    """Return a fresh validation schema for tagged proposals.

    The parser also enforces document size, unique JSON keys, finite numbers
    and nonblank text. The schema describes the decoded structure.
    """
    return _DECISION_ADAPTER.json_schema(mode="validation")
