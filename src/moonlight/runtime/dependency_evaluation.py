from dataclasses import dataclass

from moonlight.protocol.execution_plan import MAX_STEP_ID_CHARS, ExecutionPlan


@dataclass(frozen=True, kw_only=True)
class DependencyEvaluation:
    """Partition the plan's step IDs into three groups in declaration order."""

    ready_step_ids: tuple[str, ...]
    blocked_step_ids: tuple[str, ...]
    completed_step_ids: tuple[str, ...]


def evaluate_dependencies(
    plan: ExecutionPlan, *, completed_step_ids: tuple[str, ...]
) -> DependencyEvaluation:
    """Evaluate one trusted completion snapshot in plan declaration order.

    The caller supplies evidence-backed completion IDs for this plan and run.
    Invalid or inconsistent snapshots raise without returning any groups.
    Ready IDs satisfy prerequisites only. Execution authority remains with the caller.
    """
    if type(plan) is not ExecutionPlan:
        raise TypeError("Expected ExecutionPlan")
    if type(completed_step_ids) is not tuple:
        raise TypeError("Expected completed step ID tuple")
    if len(completed_step_ids) > len(plan.steps):
        raise ValueError("Invalid completed steps")
    if any(type(step_id) is not str for step_id in completed_step_ids):
        raise TypeError("Expected string step IDs")

    declared_ids = {step.step_id for step in plan.steps}
    completed_ids: set[str] = set()
    for step_id in completed_step_ids:
        if not 1 <= len(step_id) <= MAX_STEP_ID_CHARS:
            raise ValueError("Invalid completed steps")
        if step_id not in declared_ids or step_id in completed_ids:
            raise ValueError("Invalid completed steps")
        completed_ids.add(step_id)

    ready: list[str] = []
    blocked: list[str] = []
    completed: list[str] = []
    for step in plan.steps:
        prerequisites_met = all(step_id in completed_ids for step_id in step.depends_on)
        if step.step_id in completed_ids:
            if not prerequisites_met:
                raise ValueError("Inconsistent completed steps")
            completed.append(step.step_id)
        elif prerequisites_met:
            ready.append(step.step_id)
        else:
            blocked.append(step.step_id)

    return DependencyEvaluation(
        ready_step_ids=tuple(ready),
        blocked_step_ids=tuple(blocked),
        completed_step_ids=tuple(completed),
    )
