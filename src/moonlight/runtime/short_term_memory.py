"""Short-Term Memory

Maintains a bounded history of tool attempts and verified task progress for a single agent run and execution plan.
It records tool outcomes, tracks completed steps, and provides recent history as context for future LLM requests.
It can also include relevant project knowledge from LongTermMemory.

Example memory record: { "step_id": "step_1", "action": "tool", "observation": "{"ok":true}", "completed": true }

The build_request() method combines:
Original task facts.
Completed steps.
Recent tool attempts.
Optional long-term project knowledge.
Additional instructions.

It then builds a fresh model request within the token budget.
Memory is limited to 16 recent records. Only verified successful attempts can advance task progress.
This module tracks progress and provides context. It does not independently authorize or execute tools."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Literal

from moonlight.protocol.execution_plan import MAX_STEP_ID_CHARS, ExecutionPlan
from moonlight.protocol.model_request import ModelRequest, build_model_request
from moonlight.runtime.dependency_evaluation import DependencyEvaluation, evaluate_dependencies
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.runtime.long_term_memory import LongTermMemory
from moonlight.tools.tool_dispatcher import ToolCallResult, serialize_tool_result

MAX_MEMORY_RECORDS = 16


@dataclass(frozen=True, kw_only=True, repr=False)
class MemoryRecord:
    """One tool attempt with a canonical public observation."""

    step_id: str
    action: Literal["tool"]
    observation: str
    completed: bool


class ShortTermMemory:
    """Keep bounded attempt history and verified progress for one trusted run and plan.

    The single writer supplies actual tool outcomes and verifies completion independently.
    Readiness and prior observations never grant execution authority.
    """

    def __init__(self, *, execution: AgentExecutionContext, plan: ExecutionPlan) -> None:
        if type(execution) is not AgentExecutionContext:
            raise TypeError("Expected AgentExecutionContext")
        if type(plan) is not ExecutionPlan:
            raise TypeError("Expected ExecutionPlan")

        self._execution = execution
        self._plan = plan
        self._records: tuple[MemoryRecord, ...] = ()
        self._progress = evaluate_dependencies(plan, completed_step_ids=())

    @property
    def records(self) -> tuple[MemoryRecord, ...]:
        """Return retained attempts in chronological order."""
        return self._records

    @property
    def progress(self) -> DependencyEvaluation:
        """Return the current partition in plan order."""
        return self._progress

    def record_tool(self, *, step_id: str, outcome: ToolCallResult, completed: bool) -> None:
        """Record an actual attempt and advance progress only on verified success."""
        if type(step_id) is not str:
            raise TypeError("Expected step ID")
        if type(completed) is not bool:
            raise TypeError("Expected completion flag")
        if (
            not 1 <= len(step_id) <= MAX_STEP_ID_CHARS
            or step_id not in self._progress.ready_step_ids
        ):
            raise ValueError("Step is not ready")

        observation = serialize_tool_result(outcome)
        progress = self._progress
        if completed:
            if outcome["ok"] is not True:
                raise ValueError("Failed attempt cannot complete step")
            progress = evaluate_dependencies(
                self._plan, completed_step_ids=(*progress.completed_step_ids, step_id)
            )

        record = MemoryRecord(
            step_id=step_id, action="tool", observation=observation, completed=completed
        )
        records = (*self._records, record)[-MAX_MEMORY_RECORDS:]
        self._records, self._progress = records, progress

    def build_request(
        self,
        *,
        count_tokens: Callable[[ModelRequest], int],
        recent_count: int = MAX_MEMORY_RECORDS,
        long_term_memory: LongTermMemory | None = None,
        request_instruction: str | None = None,
    ) -> ModelRequest:
        """Build and count a fresh request with optional project knowledge and instruction."""
        if type(recent_count) is not int:
            raise TypeError("Invalid recent count")
        if not 0 <= recent_count <= MAX_MEMORY_RECORDS:
            raise ValueError("Invalid recent count")
        if not callable(count_tokens):
            raise TypeError("Invalid token counter")

        facts = list(self._execution.context.facts)
        if long_term_memory is not None:
            if type(long_term_memory) is not LongTermMemory:
                raise TypeError("Expected LongTermMemory")
            knowledge = long_term_memory.recall(execution=self._execution)
            facts.extend(f"Project knowledge: {fact}" for fact in knowledge)
        if self._progress.completed_step_ids:
            facts.append("Completed steps: " + ",".join(self._progress.completed_step_ids))
        if recent_count:
            for record in self._records[-recent_count:]:
                completion = "true" if record.completed else "false"
                facts.append(
                    f"Step {record.step_id} | action={record.action}"
                    f" | observation={record.observation} | completed={completion}"
                )
        if request_instruction is not None:
            facts.append(request_instruction)

        context = replace(self._execution.context, facts=tuple(facts))
        return build_model_request(
            context,
            granted_permissions=self._execution.get_grants(),
            context_window_tokens=self._execution.context_window_tokens,
            reserved_output_tokens=self._execution.reserved_output_tokens,
            count_tokens=count_tokens,
        )
