from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from pydantic import BaseModel

from moonlight.tools.schemas import CreateTaskArgs, create_task_args_json_schema


@dataclass(frozen=True)
class ToolSpec:
    """Describe a tool's permission requirement and the schema factory callers invoke."""

    description: str
    args_model: type[BaseModel]
    schema_factory: Callable[[], dict[str, Any]]
    required_permission: str


def _is_permission_string(value: object) -> bool:
    return type(value) is str and value != "" and value == value.strip()


def validate_granted_permissions(granted_permissions: frozenset[str]) -> None:
    """Validate the trusted application's snapshot of effective permissions."""
    if type(granted_permissions) is not frozenset or any(
        not _is_permission_string(permission) for permission in granted_permissions
    ):
        raise TypeError("Invalid granted permissions")


def permission_allows(spec: ToolSpec, granted_permissions: frozenset[str]) -> bool:
    """Check a tool's requirement against an already validated permission snapshot."""
    required_permission = spec.required_permission
    if not _is_permission_string(required_permission):
        raise RuntimeError("Invalid tool permission configuration")
    return required_permission in granted_permissions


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
