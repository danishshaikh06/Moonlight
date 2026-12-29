# Moonlight · Module 02 · Task 02 of 12
# Agent Permission Policies

**Contract proposed for Dan’s review · Locked checklist revision 1.** Dan accepted Task 01 and requested Task 02 planning. Approval of this contract permits the understanding stage only. Read AGENTS.md. End the turn after writing the understanding report. Wait for Dan’s separate implementation approval.

## 1. Task overview

Give trusted application code one way to calculate which permissions a registered agent may exercise on the current assignment. Deliver an immutable permission map and one synchronous function. Prove through the existing offline turn that the application can withdraw permission after a tool is advertised and before the handler runs.

**Direct inspection.** [main at c2580bf](https://github.com/danishshaikh06/Moonlight/tree/c2580bf7b3ff35830b88e7f4bf7a2f041da1e5b6) contains two registered agents, one tool and a turn that calls get_grants before building the request and again before dispatching an advertised decision. Both callback checks are present before the first read. The proposed production and test paths were absent at this revision.

**Evidence boundary.** Dan confirmed the fix and accepted Task 01 in conversation. That decision supersedes the pending wording in the checklist. The historical report records 130 passing tests. No fresh post-fix run or local working tree was verified by the planner. Include U17 in the full regression evidence for this task.

## 2. Objective and purpose

Module 01 can enforce supplied grants. Task 01 resolves an ID to trusted metadata. Neither establishes how much authority that agent should receive. A caller passing every assignment permission directly to the dispatcher could accidentally let a reviewer create tasks. A static agent policy alone would ignore assignment restrictions and revocation.

Use the intersection of the registered agent’s maximum permissions and the application’s current assignment permissions. Both must allow a permission. The result is an immutable snapshot for one authorization decision.

## 3. Scope of implementation

Create one production module and one offline test file. Reuse resolve_agent, validate_granted_permissions, the real request builder and run_tool_turn. Use the latter two in tests only. No existing application or test files require edits.

Exclude authentication, project membership resolution, persistent policy management, grant mutation APIs, role inheritance, execution context construction in production, agent loops, model providers and operational handlers. Task 03 owns production execution context. This task provides the policy calculation it will consume.

## 4. What to do

- Define AGENT_PERMISSIONS as the application-owned maximum permissions for each exact agent ID.
- Implement get_effective_permissions with a mandatory keyword-only assignment snapshot, exact identity resolution and deterministic results.
- Deny by default. A registered agent without a policy has an empty maximum. An unknown ID must retain the resolver’s error.
- Test both registered identities with identical assignment inputs. Test permission removal and attempted escalation across the model await. Preserve the existing visibility and dispatch checks.

## 5. How to do it

1. Before editing, read section 7 and the applicable repository instructions. Inspect git status --short, git diff, git diff --cached and untracked files. Search the checkout for AGENT_PERMISSIONS, get_effective_permissions, agent permissions, get_grants, resolve_agent and existing policy sources. Identify conflicting work or overlapping abstractions. Write only the understanding report and stop.
2. After separate approval, recheck the checkout. In agent_permissions.py import resolve_agent from moonlight.agent_registry and validate_granted_permissions from moonlight.tool_registry. Use collections.abc.Mapping and types.MappingProxyType, consistent with the existing registries.
3. Build one module-level read-only mapping using exactly the entries in section 11. Keep its backing dictionary private by passing a fresh literal to the proxy. Values must be plain frozenset objects of plain strings. Do not store references to mutable sets.
4. In get_effective_permissions, resolve the supplied ID first. Use the returned definition’s agent_id as the lookup key. Never accept a caller-created definition object as proof of identity.
5. Validate the entire supplied assignment snapshot once with validate_granted_permissions, even for a reviewer or an empty policy. Check before any intersection so malformed members cannot be silently discarded. Do not coerce or sanitize input.
6. Read the ceiling by exact resolved ID with an empty frozenset fallback. Return the set intersection as a plain frozenset. No union, mutation, role lookup, registry scan or caching. Do not dynamically derive the ceiling from currently registered tools.
7. Document caller responsibilities, empty results and revocation semantics. For the offline integration tests, provide a local zero-argument get_grants callback bound to the trusted agent ID. Each callback invocation must read the current application snapshot and call get_effective_permissions again. Do not capture a previously computed result as the callback’s return value.
8. Write section 15 tests. Inspect the changes manually, including untracked files. Give Dan the commands and wait for his evidence.

## 6. What NOT to do

- Never accept authority from model JSON, user text, role labels, prompt contents, a handler binding or a tool’s presence in TOOL_REGISTRY. No prefix, wildcard, case-insensitive, administrator or manager bypass.
- Do not give every registered agent tasks:create. Do not generate a new permission such as tasks:read for the reviewer. No current tool consumes it.
- Never fall back to a known agent for a miss. Do not default a missing assignment input to the policy maximum.
- No second agent registry or permission-string validator. Do not copy dispatch logic, change AgentDefinition or AgentContext, add production callbacks, or replace the existing application grant reader interface.
- No global effective grants, revocation list, database, policy engine, plugin system, dependency, CLI, configuration change, background process or Task 03 work.
- Preserve existing tests and local edits. No Git writes, branches, staging, commits, pushes, CI, installs, project test runs or automated verification by either agent.

## 7. Existing files and components to inspect

| Repository path | Inspect for |
|---|---|
| AGENTS.md and applicable nested AGENTS.md files | Roles, approval gates, testing restrictions and scope |
| docs/implementation/module-02/checklist.md and checklist_completion_summary.md | Locked order, historical Task 01 state and approval records |
| docs/implementation/module-02/task-01/task.md and its sibling reports | Stable IDs, fixed lookup errors and separation of policy from identity |
| docs/implementation/module-01/task-05/, task-08/ and task-09/ under module-01 | Existing permission, request and turn contracts and evidence |
| src/moonlight/agent_registry.py and tests/test_agent_registry.py | AGENT_REGISTRY, resolve_agent, exact IDs and immutable mapping convention |
| src/moonlight/tool_registry.py and src/moonlight/tool_dispatcher.py | validate_granted_permissions, permission_allows, required_permission, execution authorization and canonical results |
| src/moonlight/model_request.py and src/moonlight/tool_turn.py | Visible tools, request projection, captured names, get_grants and callback guards |
| tests/test_model_request.py, tests/test_tool_dispatcher.py and tests/test_tool_turn.py | M13, P01–P12, U01, U04–U05, U13, U16–U17 and offline fixture patterns |
| pyproject.toml, uv.lock and src/moonlight/__init__.py | Python support, dependency baseline and CLI |

If the local checkout conflicts with the contract, preserve unrelated changes. Report the exact discrepancy before expanding scope. Do not reopen Task 01 or edit the callback checks under this assignment.

## 8. Files expected to be created or modified

Repository-relative paths. Dan creates only docs/implementation/module-02/task-02/ if absent. Reuse the existing module, package and test directories. No deletions. No existing application code or test file changes.

| Directory | File | Owner and timing |
|---|---|---|
| docs/implementation/module-02/task-02/ | task.md | Dan places this contract. Coding agent reads only. |
| docs/implementation/module-02/task-02/ | task_summary.md | Coding agent creates before implementation and stops. |
| src/moonlight/ | agent_permissions.py | Coding agent creates after explicit implementation approval. |
| tests/ | test_agent_permissions.py | Coding agent creates after explicit implementation approval. |
| docs/implementation/module-02/task-02/ | task_completed_summary.md | Coding agent creates at evidence review or for a documented blocker. |
| docs/implementation/module-02/ | checklist.md | Coding agent updates only after the completion report and separate documentation approval. |
| docs/implementation/module-02/ | checklist_completion_summary.md | Same gate. Preserve existing history. Planner owns final module closeout. |

The short task_summary.md must contain eleven labeled bullets covering objective, functionality, approach and sequence, existing files to modify, new files, practices, exclusions, tests and Dan’s commands, expected result, concerns and proposed deviations. Explain the two permission sources and why get_grants must recompute. Use “None” where appropriate. End with **Awaiting Dan’s approval to implement this task.** End the turn. On corrections revise only this report and stop again.

## 9. Architectural requirements

**Policy decision for Dan.** Allow planning.planner to receive tasks:create only for assignments where trusted application code explicitly permits creating tasks. Keep quality.reviewer limited to examining supplied evidence. An empty assignment set makes either agent unable to call tools. Approval of planning work alone never implies permission to write tasks.

A fixed maximum is easy to inspect and aligns with the two static definitions. An assignment-only policy would omit role restrictions. An agent-only policy would prevent task-level withdrawal. Intersection enforces both restrictions without a mutable shared policy service. Policy changes require code review. Assignment changes are visible at the next read.

The application binds a trusted identity and a scoped assignment. This function calculates a value. The request builder filters the tools shown to the model. The turn retains the original names. The dispatcher enforces current grants. Keep the dependency direction from agent_permissions to the existing registries. Never import the new module into either registry.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Prefer one small pure function and one mapping. No class hierarchy, configurable policy language or redundant helper.
- **Architecture.** Keep identity, application policy and execution enforcement separate. Reuse existing interfaces. No circular dependencies or side effects on import beyond static definitions.
- **Quality.** Use descriptive names, explicit annotations, ordinary set operations and focused docstrings. Remove unused imports. Explain the fallback and policy boundary without commenting on obvious syntax.
- **Maintainability.** Follow repository naming and layout. Avoid scans on every call, hidden state and unrelated formatting. Keep changes local and documented.
- **Security.** Validate trusted inputs as a contract, give no implicit authority and exclude secrets, identifiers and grant contents from new diagnostics. Never execute untrusted data.
- **Testing.** Use actual definitions, validators, builders and turn code. Exercise negative and failure cases. No mocks, registry patches or weakened assertions.
- **Change management.** Review all changed paths and protect local work. Explain deviations and wait for approval before changing policy, signatures, scope or dependencies.

## 11. Required inputs and outputs

Public interface in moonlight.agent_permissions. No package-root re-export.

- AGENT_PERMISSIONS has type Mapping[str, frozenset[str]].
- get_effective_permissions(agent_id: str, *, allowed_permissions: frozenset[str]) -> frozenset[str]

| Registered ID | Exact policy maximum | Rationale |
|---|---|---|
| planning.planner | frozenset({"tasks:create"}) | May propose a task creation when the assignment also permits it |
| quality.reviewer | frozenset() | Reviews supplied evidence with no tool authority |

Use the literal approved permission as the policy ceiling. A tool metadata change must never silently widen it. Verify the current create_task requirement independently in tests.

| Agent | Application allows | Effective result |
|---|---|---|
| planning.planner | tasks:create and tasks:delete | tasks:create only |
| planning.planner | Empty set | Empty set |
| planning.planner | * or tasks:* alone | Empty set |
| quality.reviewer | tasks:create | Empty set |
| Any unregistered ID | Any set | Resolver error, no result |

The application supplies the current permissions already limited by the relevant user, project and task. This task does not compute those upstream restrictions. Syntactically valid unrelated tokens are inert. Return a built-in frozenset, including for empty results. Snapshot equality matters. Distinct object allocation is unnecessary. Do not mutate either input or policy.

## 12. Dependencies and integration requirements

The reviewed project supports Python ≥3.11. Pydantic 2.14.4 and pydantic-core 2.50.5 are locked. No new packages, external services, configuration, credentials, migrations or database changes. Use the standard library plus existing Moonlight interfaces. The grant reader’s zero-argument signature is unchanged.

References for the design are [Python set operations](https://docs.python.org/3.11/library/stdtypes.html#set-types-set-frozenset), [read-only mapping proxies](https://docs.python.org/3.11/library/types.html#types.MappingProxyType) and [OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html). The two policy entries are Moonlight decisions for Dan’s approval.

## 13. Error handling requirements

| Condition in evaluation order | Outcome |
|---|---|
| Missing or positional allowed_permissions, missing agent_id or unexpected keyword | Python argument binding TypeError. Do not assert interpreter wording. |
| Invalid or unknown agent ID | Propagate resolve_agent errors unchanged. Non-plain string raises TypeError, empty or whitespace-containing ID raises ValueError, both with “Invalid agent ID”. Unknown ID raises KeyError with the sole argument “Unknown agent”. |
| Invalid assignment snapshot | Propagate TypeError with “Invalid granted permissions” from validate_granted_permissions. This applies even when the agent’s ceiling is empty. |
| Valid registered ID without a policy entry | Empty frozenset, never all supplied permissions. |
| Valid snapshot with no shared permission | Empty frozenset. A normal denial is not an application error. |

Do not catch and translate errors, retry or fall back to stale authority. If the new function raises inside get_grants, the existing turn propagates that callback exception. Distinguish this from a reader that directly returns an invalid snapshot to the dispatcher. No handler should run in either failure path.

## 14. Security requirements

Resolve trusted IDs only. A string matching a registered ID cannot authenticate a user. Do not offer a client endpoint for selecting agents or issuing grants. The application must scope inputs and prevent direct bypass of the reader. The existing dispatcher still accepts trusted snapshots and cannot determine how they were computed.

Recompute before execution. Revocation between advertisement and dispatch must prevent invocation. A permission added after the original offer cannot expose a hidden tool within that turn. Revocation cannot cancel an operation already entered. No claim of atomic revocation, resource ownership enforcement, process isolation or automatic rollback.

## 15. Testing instructions

**The coding agent writes test code. Dan runs it.** Add exactly 14 unittest methods using IDs G01–G14, subTest for variants and IsolatedAsyncioTestCase for async cases. Keep all fixtures local. Assert explicit exception types and args, with no raw sentinel disclosure. Check the original map and inputs remain unchanged.

| ID | Setup and action | Expected result |
|---|---|---|
| G01 Policy baseline | Inspect the mapping, compare its exact keys with the two registered IDs and compare the planner grant to the current create_task requirement. | Both IDs resolve, values are exact frozensets, only the planner has tasks:create. No privileged default. |
| G02 Read-only policy | Attempt insertion, replacement and deletion. Attempt to add a member to a stored set. | Mapping writes raise TypeError, add is unavailable and raises AttributeError. Policy unchanged. |
| G03 Exact and extra | Evaluate planner with tasks:create alone and with unrelated valid tokens. | Exact built-in frozenset containing only tasks:create in both cases. |
| G04 Restriction | Try empty, unrelated, wildcard, prefix, suffix, changed case and admin-only snapshots for the planner. | Every result is empty. No implied authority. |
| G05 Reviewer | Use the reviewer with empty, planner and broad mixed snapshots. | Always empty. No role inheritance. |
| G06 ID precedence | Pass None, bool, str subclass, blank, padded, unknown and role-only IDs, including one combined with an invalid snapshot. | Exact resolver exceptions before snapshot validation. No echoed unknown ID. |
| G07 Binding and containers | Omit the second input, pass it positionally, supply an unexpected grants field, then try None, str, list, mutable set, dict and frozenset subclass. | Binding TypeError or existing fixed validator TypeError as applicable. |
| G08 Bad members | Mix tasks:create with a number, None, blank, padded token and distinct str-subclass token separately for both agents. | Reject the entire snapshot, including for the reviewer. No partial result. |
| G09 Independent snapshots | Interleave planner allowed, reviewer allowed, planner revoked and planner restored. Keep the first result. | Results are respectively create, empty, empty and create. Original result and policy remain unchanged. |
| G10 Request projection | With identical assignment grants, resolve each ID, construct real AgentContext values and call build_model_request using computed permissions. | Only planner sees create_task. Reviewer sees no tools. Neither request contains permission fields or internal IDs. |
| G11 Authorized turn | Run the real turn with a stable planner assignment and valid decision. Record both reader calls, request and typed handler input. | Two policy evaluations, one response, one CreateTaskArgs handler call and exact status-only success. |
| G12 Revocation | Start allowed. During response replace the application’s snapshot with an empty frozenset. Return a valid create_task decision. | Originally visible, second policy evaluation empty, TOOL_UNAVAILABLE and zero handler calls. |
| G13 No escalation | Try a reviewer with tasks:create and a planner starting empty whose assignment gains tasks:create during response. In each case propose the hidden tool anyway. | Empty advertised list, one grant read, TOOL_UNAVAILABLE and zero handler calls. |
| G14 Invalid refresh | Start with planner allowed. During response replace the snapshot with a mutable set. | Second calculation raises the fixed validator TypeError through the reader. Two reads, zero handler calls, no retry or fabricated result. |

For G10–G14 use trusted IDs and registered role and prompt, synthetic project and task IDs, a short objective and assignment, empty tuple of facts, window 100, reserve 20 and a read-only counter returning 50. For turns use a recording async create_task handler returning a dictionary with a synthetic private marker. Bind the reader to the same agent used for context. Use this valid offline decision.

```json
{"name":"create_task","arguments":{"title":"Review change","description":"Review the proposed change for correctness.","department":"quality","priority":"normal"}}
```

Compare exact turn strings against independent literals. Success is `{"ok":true}`. Denial is `{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}`. No private marker may appear.

Inspect the missing-policy fallback directly because all current registered IDs have entries. Do not patch the registry to manufacture a missing entry. Check for no cached decision, no registry scan and no mutation. Existing U16 covers overlapping turns. G09 covers policy isolation. No new network, persistence, authentication, external dependency or concurrent write path. No timing threshold.

**Handoff for Dan** — From the Moonlight root in WSL with uv and the locked environment, run each command and capture its immediate exit status.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_agent_permissions.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expected on the stated baseline are 14 focused and 144 total passing, exit 0, no failures, errors or skips. Full includes focused. Verify U17 appears and passes in the new full output. Reconcile discovery differences. Provide Dan the working directory, prerequisites, commands, IDs, revision and reviewed file fingerprints. Request actual counts, exits, warnings and sanitized failures. Say **Awaiting Dan’s test results** and stop. Distinguish environment failures from defects. Require fresh results after affected edits.

## 16. Expected results and gains

The same assignment snapshot permits a planner to create a task and prevents a reviewer from doing so. A trusted reader can withdraw permission during a turn without editing the registry. Task 03 can reuse the function when binding identity and execution context. Existing application consumers stay unchanged until that integration is approved.

## 17. Acceptance criteria

| Criterion | Evidence required |
|---|---|
| A. Exact immutable ceilings and intersection | G01–G05, G09 and fallback inspection |
| B. No identity or validation bypass | G06–G08, G14 and review of resolver and validator reuse |
| C. Visibility, execution and revocation agree | G10–G14 through real Module 01 interfaces |
| D. No scope expansion or regression | Reviewed file identities, approvals, focused results and full results including U17 |

## 18. Completion checklist

- [ ] Confirm separate approval of the contract and the latest understanding report before edits.
- [ ] Review tracked and untracked changes, preserve earlier files and map A–D to evidence.
- [ ] First create docs/implementation/module-02/task-02/task_completed_summary.md. Record functionality, approach, file actions and purposes, revision, fingerprints, approvals, commands, exits, counts, security, edge cases, regressions, deviations with reasons and approval, limitations, unverified behavior and debt. Distinguish inspection from Dan’s executed evidence.
- [ ] Select one evidence-backed status from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required evidence blocks completion.
- [ ] After creating the report, request Dan’s explicit approval to update docs/implementation/module-02/checklist.md and docs/implementation/module-02/checklist_completion_summary.md. Stop and wait before either change. Approval to update records is distinct from task acceptance.
- [ ] Once authorized, if either record omits earlier work, inspect Section 18 of docs/implementation/module-02/task-01/task.md. Cross-check its requirements against the sibling task_completed_summary.md and evidence of Dan’s approvals and acceptance.
- [ ] Preserve the previous pending status as history and record Dan’s subsequent Task 01 acceptance only with supporting evidence. Identify missing reports or contradictions and ask Dan before recording uncertain facts. Do not infer acceptance from a completion report.
- [ ] Update both authorized records with verified outcomes, status and approval history. Preserve the locked sequence and prior decisions. Never mark unverified work complete.
- [ ] Stop. Do not start Task 03 or module closeout.

## 19. Known constraints and assumptions

The policy maxima, exact function name and mandatory application allowlist are proposed for Dan’s approval. The only current registered tool is create_task. This module computes permissions for a supplied scope. It does not establish the caller’s identity or independently verify scope ownership. The new records are code-owned, process-local and changed through review. Escalate material checkout differences before implementation.
