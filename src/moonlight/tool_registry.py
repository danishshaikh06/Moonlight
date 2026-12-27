from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from pydantic import BaseModel

from moonlight.schemas import CreateTaskArgs, create_task_args_json_schema


@dataclass(frozen=True)
class ToolSpec:
    """Describe a tool's permission requirement and the schema factory callers invoke."""

    description: str
    args_model: type[BaseModel]
    schema_factory: Callable[[], dict[str, Any]]
    required_permission: str


TOOL_REGISTRY: Mapping[str, ToolSpec] = MappingProxyType(
    {
        "create_task": ToolSpec(
            description="Create a Moonlight task with a title, description, department and priority.",
            args_model=CreateTaskArgs,
            schema_factory=create_task_args_json_schema,
            required_permission="tasks:create",
        ),
    }
)
