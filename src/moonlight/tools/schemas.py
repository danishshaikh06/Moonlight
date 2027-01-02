"""Create Task Schema

Defines and validates the arguments required by the create_task tool.
Ensures that the LLM provides valid task details before they reach the task handler.

Validates:
Title and description length and non-empty text.
Allowed department and priority values.
Rejects extra fields and incorrect data types.

Also generates a JSON Schema that can be shared with the LLM.
Example: { "title": "Fix login issue", "description": "Users cannot log in to the application.", "department": "engineering", "priority": "high" }
This module only validates arguments. It does not create tasks or check permissions."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CreateTaskArgs(BaseModel):
    """Validate the arguments proposed for a create_task call."""

    model_config = ConfigDict(strict=True, extra="forbid")

    title: str = Field(min_length=5, max_length=120)
    description: str = Field(min_length=20, max_length=4000)
    department: Literal["planning", "engineering", "quality", "delivery", "intelligence"]
    priority: Literal["low", "normal", "high", "critical"]

    @field_validator("title", "description", mode="after")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text must contain a non-whitespace character.")
        return value


def create_task_args_json_schema() -> dict[str, Any]:
    """Return the input JSON Schema for CreateTaskArgs.

    Callers can modify their copy without affecting later calls. Validate
    incoming arguments with CreateTaskArgs.model_validate, which also rejects
    whitespace-only text that satisfies the schema's length bounds.
    """
    return CreateTaskArgs.model_json_schema(mode="validation")
