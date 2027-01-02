"""Long-Term Memory

Stores approved knowledge facts for a specific project and agent.

It provides three main operations:
remember(): Store a new approved fact.
recall(): Retrieve previously stored facts.
forget(): Remove a previously stored fact.

Each fact must be:
Approved by trusted application code.
Non-empty and printable.
Maximum 512 characters.

Memory is limited to 16 unique facts per project and agent.

Example: { "project_id": "project_01", "agent_id": "planning.planner", "facts": [ "The backend uses FastAPI", "Authentication currently uses session tokens" ] }

Access is restricted to the same project and agent that own the memory scope.
This implementation stores facts in memory within a single process. It does not provide permanent database storage."""

from moonlight.runtime.execution_context import AgentExecutionContext

MAX_KNOWLEDGE_FACTS = 16
MAX_KNOWLEDGE_CHARS = 512


def _scope(execution: AgentExecutionContext) -> tuple[str, str]:
    if type(execution) is not AgentExecutionContext:
        raise TypeError("Expected AgentExecutionContext")
    return execution.context.project_id, execution.context.agent_id


def _validate_fact(fact: str) -> None:
    if type(fact) is not str:
        raise TypeError("Expected knowledge fact")
    if not 1 <= len(fact) <= MAX_KNOWLEDGE_CHARS or not fact.strip() or not fact.isprintable():
        raise ValueError("Invalid knowledge fact")


class LongTermMemory:
    """Hold approved facts for one project and agent in a single process.

    Trusted application code owns scope authorization, content approval and sequential access.
    """

    def __init__(self, *, execution: AgentExecutionContext) -> None:
        self._scope: tuple[str, str] = _scope(execution)
        self._facts: tuple[str, ...] = ()

    def _require_scope(self, execution: AgentExecutionContext) -> None:
        if _scope(execution) != self._scope:
            raise PermissionError("Knowledge scope mismatch")

    def remember(self, *, execution: AgentExecutionContext, fact: str, approved: bool) -> None:
        """Append a distinct approved fact, or raise OverflowError when full."""
        self._require_scope(execution)
        if type(approved) is not bool:
            raise TypeError("Expected knowledge approval flag")
        if not approved:
            raise PermissionError("Knowledge approval required")
        _validate_fact(fact)
        if fact in self._facts:
            return
        if len(self._facts) == MAX_KNOWLEDGE_FACTS:
            raise OverflowError("Knowledge capacity exceeded")
        self._facts = (*self._facts, fact)

    def recall(self, *, execution: AgentExecutionContext) -> tuple[str, ...]:
        """Return an ordered snapshot that stays stable after later writes."""
        self._require_scope(execution)
        return self._facts

    def forget(self, *, execution: AgentExecutionContext, fact: str) -> None:
        """Withdraw an exact fact from future snapshots if present."""
        self._require_scope(execution)
        _validate_fact(fact)
        if fact in self._facts:
            self._facts = tuple(stored_fact for stored_fact in self._facts if stored_fact != fact)
