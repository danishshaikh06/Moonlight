from collections.abc import Awaitable, Callable, Mapping
from dataclasses import InitVar, dataclass, field

from moonlight.agents.agent_permissions import get_effective_permissions
from moonlight.agents.agent_registry import resolve_agent
from moonlight.protocol.model_request import AgentContext, ModelRequest, validate_token_budget
from moonlight.tools.tool_dispatcher import ToolHandler
from moonlight.runtime.tool_turn import run_tool_turn


@dataclass(frozen=True, kw_only=True, repr=False)
class AgentExecutionContext:
    """Bind a trusted run, scoped assignment and current permission source.

    The application assigns a unique run ID and supplies authorized scope.
    Token limits apply to each request built for the run.
    """

    run_id: str
    project_id: InitVar[str]
    task_id: InitVar[str]
    objective: InitVar[str]
    assignment: InitVar[str]
    agent_id: InitVar[str]
    facts: InitVar[tuple[str, ...]]
    context_window_tokens: int
    reserved_output_tokens: int
    read_allowed_permissions: Callable[[str, str, str, str], frozenset[str]]
    context: AgentContext = field(init=False)

    def __post_init__(
        self,
        project_id: str,
        task_id: str,
        objective: str,
        assignment: str,
        agent_id: str,
        facts: tuple[str, ...],
    ) -> None:
        if type(self.run_id) is not str:
            raise TypeError("Invalid run ID")
        if not self.run_id or any(character.isspace() for character in self.run_id):
            raise ValueError("Invalid run ID")

        definition = resolve_agent(agent_id)
        context = AgentContext(
            project_id=project_id,
            task_id=task_id,
            agent_id=definition.agent_id,
            role=definition.role,
            system_prompt=definition.system_prompt,
            objective=objective,
            assignment=assignment,
            facts=facts,
        )
        validate_token_budget(self.context_window_tokens, self.reserved_output_tokens)
        if not callable(self.read_allowed_permissions):
            raise TypeError("Invalid permission reader")
        object.__setattr__(self, "context", context)

    def get_grants(self) -> frozenset[str]:
        """Read current grants using run, project, task and agent IDs in that order."""
        context = self.context
        allowed_permissions = self.read_allowed_permissions(
            self.run_id, context.project_id, context.task_id, context.agent_id
        )
        return get_effective_permissions(context.agent_id, allowed_permissions=allowed_permissions)

    async def run_turn(
        self,
        *,
        handlers: Mapping[str, ToolHandler],
        count_tokens: Callable[[ModelRequest], int],
        respond: Callable[[ModelRequest], Awaitable[str]],
    ) -> str:
        """Run one existing tool turn with the bound scope, grants and token limits."""
        return await run_tool_turn(
            self.context,
            get_grants=self.get_grants,
            handlers=handlers,
            context_window_tokens=self.context_window_tokens,
            reserved_output_tokens=self.reserved_output_tokens,
            count_tokens=count_tokens,
            respond=respond,
        )
