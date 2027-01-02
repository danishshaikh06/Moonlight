"""Model Request Builder

Builds the structured request that will be sent to the LLM.
It collects the agent's system instructions, role, task information, facts, and tools for which the agent has effective permissions.
It also validates the token budget to ensure the request fits within the model's context window.

Example request: { "system": "You are a planning agent.", "role": "planner", "task": { "objective": "Complete project planning", "assignment": "Create a development task", "facts": ["Project deadline is next week"] }, "tools": [ { "name": "create_task", "description": "Create a new task", "input_schema": {} } ] }

Only tools allowed by the agent's effective permissions are included.
This module prepares the request but does not call the LLM or execute tools. The resulting request is passed to the model responder."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, TypedDict

from moonlight.tools.tool_registry import (
    TOOL_REGISTRY,
    permission_allows,
    validate_granted_permissions,
)


@dataclass(frozen=True, kw_only=True, repr=False)
class AgentContext:
    """Hold the trusted application's role instructions and scoped task snapshot."""

    project_id: str
    task_id: str
    agent_id: str
    role: str
    system_prompt: str
    objective: str
    assignment: str
    facts: tuple[str, ...]

    def __post_init__(self) -> None:
        if type(self.facts) is not tuple:
            raise TypeError("Invalid agent context")
        text_fields = (
            self.project_id,
            self.task_id,
            self.agent_id,
            self.role,
            self.system_prompt,
            self.objective,
            self.assignment,
            *self.facts,
        )
        if any(type(value) is not str for value in text_fields):
            raise TypeError("Invalid agent context")
        if any(not value.strip() for value in text_fields):
            raise ValueError("Invalid agent context")


class TaskData(TypedDict):
    objective: str
    assignment: str
    facts: list[str]


class ToolDefinition(TypedDict):
    name: str
    description: str
    input_schema: dict[str, Any]


class ModelRequest(TypedDict):
    system: str
    role: str
    task: TaskData
    tools: list[ToolDefinition]


def validate_token_budget(context_window_tokens: int, reserved_output_tokens: int) -> None:
    """Validate the per-request context window and reserved output limit."""
    if type(context_window_tokens) is not int or type(reserved_output_tokens) is not int:
        raise TypeError("Invalid token budget")
    if not 0 < reserved_output_tokens < context_window_tokens:
        raise ValueError("Invalid token budget")


def _require_callable(value: object, error: str) -> None:
    """Raise TypeError with a fixed message if value is not callable."""
    if not callable(value):
        raise TypeError(error)


def build_model_request(
    context: AgentContext,
    *,
    granted_permissions: frozenset[str],
    context_window_tokens: int,
    reserved_output_tokens: int,
    count_tokens: Callable[[ModelRequest], int],
) -> ModelRequest:
    """Build a scoped request within the supplied counter's token budget.

    Trusted application code selects the role instructions and task context and
    supplies effective grants separately. Dispatch reauthorizes any proposed
    tool call against current grants.

    The synchronous counter must treat the complete request as read-only and
    include framing, instructions, role, task data and visible tool schemas.
    A later adapter must account for the actual provider representation.
    """
    if type(context) is not AgentContext:
        raise TypeError("Invalid agent context")
    validate_token_budget(context_window_tokens, reserved_output_tokens)
    _require_callable(count_tokens, "Invalid token counter")
    validate_granted_permissions(granted_permissions)

    tools: list[ToolDefinition] = []
    for name, spec in TOOL_REGISTRY.items():
        if permission_allows(spec, granted_permissions):
            tools.append(
                {
                    "name": name,
                    "description": spec.description,
                    "input_schema": spec.schema_factory(),
                }
            )

    request: ModelRequest = {
        "system": context.system_prompt,
        "role": context.role,
        "task": {
            "objective": context.objective,
            "assignment": context.assignment,
            "facts": list(context.facts),
        },
        "tools": tools,
    }
    input_tokens = count_tokens(request)
    if type(input_tokens) is not int:
        raise TypeError("Invalid token count")
    if input_tokens <= 0:
        raise ValueError("Invalid token count")
    if input_tokens + reserved_output_tokens > context_window_tokens:
        raise ValueError("Context window exceeded")
    return request
