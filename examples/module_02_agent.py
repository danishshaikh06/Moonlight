import asyncio
import json
import sys
from collections.abc import Sequence

from pydantic import BaseModel

from moonlight.protocol.agent_decision import ToolDecision
from moonlight.protocol.execution_plan import PlanStep
from moonlight.protocol.model_request import ModelRequest
from moonlight.runtime.agent_loop import run_agent_loop
from moonlight.runtime.execution_budget import BudgetLimits
from moonlight.runtime.execution_context import AgentExecutionContext
from moonlight.tools.schemas import CreateTaskArgs
from moonlight.tools.tool_dispatcher import ToolSuccess


def matches_fresh_write(
    records: Sequence[CreateTaskArgs], position: int, expected: CreateTaskArgs
) -> bool:
    return len(records) == position + 1 and records[position] == expected


async def checkpoint() -> dict[str, object]:
    scope = ("checkpoint", "authentication", "plan-authentication", "planning.planner")
    run_id, project_id, task_id, agent_id = scope

    def read_permissions(run: str, project: str, task: str, agent: str) -> frozenset[str]:
        if (run, project, task, agent) == scope:
            return frozenset({"tasks:create"})
        return frozenset()

    execution = AgentExecutionContext(
        run_id=run_id,
        project_id=project_id,
        task_id=task_id,
        agent_id=agent_id,
        objective="Plan a user authentication feature",
        assignment="Create requirements and verification planning tasks in prerequisite order.",
        facts=("Use synthetic planning data for the offline checkpoint.",),
        context_window_tokens=8_000,
        reserved_output_tokens=512,
        read_allowed_permissions=read_permissions,
    )
    limits = BudgetLimits(
        max_steps=6,
        max_tokens=32_000,
        max_cost_units=64_000,
        max_duration_ns=30_000_000_000,
        max_consecutive_tool_calls=1,
        input_cost_per_token=1,
        output_cost_per_token=2,
    )
    expected = {
        "requirements": CreateTaskArgs(
            title="Define authentication requirements",
            description="Document sign-in, sign-out, and account recovery requirements.",
            department="planning",
            priority="high",
        ),
        "verification": CreateTaskArgs(
            title="Plan authentication verification",
            description="Plan checks for the documented authentication requirements.",
            department="quality",
            priority="normal",
        ),
    }
    plan_response = json.dumps(
        {
            "steps": [
                {
                    "step_id": "requirements",
                    "instruction": "Create the authentication requirements task.",
                    "depends_on": [],
                },
                {
                    "step_id": "verification",
                    "instruction": "Create the dependent authentication verification task.",
                    "depends_on": ["requirements"],
                },
            ]
        }
    )
    responses = (
        plan_response,
        *(
            json.dumps({"kind": "tool", "name": "create_task", "arguments": task.model_dump()})
            for task in expected.values()
        ),
        json.dumps({"kind": "final", "answer": "Created both authentication planning tasks."}),
    )
    records: list[CreateTaskArgs] = []
    model_calls = 0
    handler_calls = 0
    write_position = 0

    async def respond(request: ModelRequest) -> str:
        nonlocal model_calls, write_position
        reply_index = model_calls
        model_calls += 1
        if reply_index == 2:
            facts = request["task"]["facts"]
            observation = (
                'Step requirements | action=tool | observation={"ok":true} | completed=true'
            )
            if "Completed steps: requirements" not in facts or observation not in facts:
                raise RuntimeError(
                    "First verified effect is missing from the second action request"
                )
        write_position = len(records)
        return responses[reply_index]

    async def create_task(args: BaseModel) -> dict[str, bool]:
        nonlocal handler_calls
        handler_calls += 1
        if not isinstance(args, CreateTaskArgs):
            raise TypeError("Expected validated task arguments")
        records.append(args)
        return {"recorded": True}

    def verify_effect(
        bound_execution: AgentExecutionContext,
        step: PlanStep,
        call: ToolDecision,
        _outcome: ToolSuccess,
    ) -> bool:
        expected_task = expected.get(step.step_id)
        return (
            bound_execution is execution
            and call.name == "create_task"
            and expected_task is not None
            and matches_fresh_write(records, write_position, expected_task)
        )

    def count_tokens(request: ModelRequest) -> int:
        # Serialized character count is a deterministic proxy for this offline fixture.
        return len(json.dumps(request))

    result = await run_agent_loop(
        execution=execution,
        limits=limits,
        handlers={"create_task": create_task},
        count_tokens=count_tokens,
        respond=respond,
        verify_effect=verify_effect,
    )
    if (
        result.status != "completed"
        or result.completed_step_ids != tuple(expected)
        or records != list(expected.values())
        or model_calls != 4
        or handler_calls != 2
        or result.budget.steps != 6
    ):
        raise RuntimeError("Unexpected checkpoint evidence")
    return {
        "completed_step_ids": result.completed_step_ids,
        "records": [record.model_dump() for record in records],
        "model_calls": model_calls,
        "handler_calls": handler_calls,
        "admitted_steps": result.budget.steps,
    }


def main(args: Sequence[str]) -> int:
    if tuple(args) != ("checkpoint",):
        print("Usage: python examples/module_02_agent.py checkpoint", file=sys.stderr)
        return 2
    try:
        evidence = asyncio.run(checkpoint())
    except Exception:
        print("Checkpoint failed.", file=sys.stderr)
        return 1
    print(json.dumps(evidence))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
