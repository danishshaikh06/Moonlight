"""Execution Plan Schema

Defines and validates the execution plan proposed by the LLM.
Ensures that the plan contains valid steps, unique IDs, and correctly defined dependencies without circular dependencies.

Each step contains:
step_id: Unique identifier.
instruction: What needs to be done.
depends_on: Steps that must be completed first.

Example: { "steps": [ { "step_id": "step_1", "instruction": "Design the database schema", "depends_on": [] }, { "step_id": "step_2", "instruction": "Implement database models", "depends_on": ["step_1"] } ] }

Also provides functions to parse and validate an LLM-generated plan and generate its JSON Schema.
This module only validates the proposed plan. It does not execute steps or manage their actual completion."""

from graphlib import CycleError, TopologicalSorter
from typing import Annotated, Any, Self

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, field_validator, model_validator

from moonlight.protocol.decision_json import decode_decision_object

MAX_PLAN_STEPS = 128
MAX_STEP_ID_CHARS = 64
MAX_INSTRUCTION_CHARS = 2000

_StepId = Annotated[
    str, Field(min_length=1, max_length=MAX_STEP_ID_CHARS, pattern=r"^[A-Za-z][A-Za-z0-9_-]*$")
]


def _as_tuple(value: object) -> object:
    if type(value) is list:
        return tuple(value)
    if type(value) is tuple:
        return value
    raise ValueError("Expected a list or tuple")


class PlanStep(BaseModel):
    """Describe a proposed step and its explicitly ordered prerequisites."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    step_id: _StepId
    instruction: Annotated[str, Field(min_length=1, max_length=MAX_INSTRUCTION_CHARS)]
    depends_on: Annotated[
        tuple[_StepId, ...],
        Field(min_length=0, max_length=MAX_PLAN_STEPS - 1),
        BeforeValidator(_as_tuple),
    ]

    @field_validator("instruction")
    @classmethod
    def _require_nonblank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Step instruction must contain a non-whitespace character")
        return value


class ExecutionPlan(BaseModel):
    """Hold a proposed decomposition in the author's order."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)

    steps: Annotated[
        tuple[PlanStep, ...],
        Field(min_length=1, max_length=MAX_PLAN_STEPS),
        BeforeValidator(_as_tuple),
    ]

    @model_validator(mode="after")
    def _validate_prerequisites(self) -> Self:
        step_ids = {step.step_id for step in self.steps}
        if len(step_ids) != len(self.steps):
            raise ValueError("Duplicate step ID")

        for step in self.steps:
            prerequisites = set(step.depends_on)
            if len(prerequisites) != len(step.depends_on):
                raise ValueError("Duplicate prerequisite")
            if step.step_id in prerequisites:
                raise ValueError("Step depends on itself")
            # graphlib would otherwise create nodes for undeclared predecessors.
            if not prerequisites.issubset(step_ids):
                raise ValueError("Unknown prerequisite")

        graph = {step.step_id: step.depends_on for step in self.steps}
        try:
            TopologicalSorter(graph).prepare()
        except CycleError:
            raise ValueError("Cyclic prerequisites") from None
        return self


def parse_execution_plan(response: str) -> ExecutionPlan:
    """Validate one bounded plan proposal without executing its instructions."""
    try:
        decoded = decode_decision_object(response)
        return ExecutionPlan.model_validate(decoded, strict=True)
    except (ValueError, RecursionError):
        raise ValueError("Invalid execution plan") from None


def execution_plan_json_schema() -> dict[str, Any]:
    """Return a fresh input schema for a plan and its steps.

    Runtime validation also checks document size, unique decoded keys, nonblank
    text, unique step IDs and prerequisites, resolved references and cycles.
    """
    return ExecutionPlan.model_json_schema(mode="validation")
