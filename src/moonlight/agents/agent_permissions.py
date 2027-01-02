"""Agent Permission Manager

Defines the maximum permissions for each agent and calculates its effective permissions using the current application grants.
An agent can only perform actions allowed by both its policy and the permissions granted by the application.

Example: { "planning.planner": ["tasks:create"], "quality.reviewer": [] }

If the application grants: {"tasks:create"}
The planner receives: {"tasks:create"}
The reviewer receives: set()

Permissions are calculated using set intersection. This ensures agents cannot exceed their assigned policy or application grants.
Permissions should be recalculated before tool execution so that revoked grants are respected."""

from collections.abc import Mapping
from types import MappingProxyType

from moonlight.agents.agent_registry import resolve_agent
from moonlight.tools.tool_registry import validate_granted_permissions

AGENT_PERMISSIONS: Mapping[str, frozenset[str]] = MappingProxyType(
    {
        "planning.planner": frozenset({"tasks:create"}),
        "quality.reviewer": frozenset(),
    }
)


def get_effective_permissions(
    agent_id: str, *, allowed_permissions: frozenset[str]
) -> frozenset[str]:
    """Intersect the agent's policy ceiling with the current assignment grants.

    Trusted application code supplies the registered identity and grants scoped
    to the user, project and task. A missing policy or no shared grants gives an
    empty result. Recompute with the latest assignment grants before dispatch so
    revocation applies to the next authorization check.
    """
    definition = resolve_agent(agent_id)
    validate_granted_permissions(allowed_permissions)
    ceiling = AGENT_PERMISSIONS.get(definition.agent_id, frozenset())
    return ceiling & allowed_permissions
