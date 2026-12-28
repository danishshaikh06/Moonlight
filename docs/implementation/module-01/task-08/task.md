# Moonlight · Module 01 · Task 08 of 09
# Build a scoped, budgeted model request

**Contract for review · Locked checklist revision 1.** Dan approved the sequence and planning. Approval of this contract permits only the understanding report. Follow AGENTS.md. Stop after the report for separate implementation approval.

## 1. Task overview

Build one internal model request from a trusted application’s role-specific instructions, selected task context, available permissions and token limits. Consume the registry from Task 03 and preserve Task 05 enforcement. Task 09 will use the request in an offline single-turn workflow.

Reviewed [main at 88006cc](https://github.com/danishshaikh06/Moonlight/tree/88006cc102b2458b7de0eb14648676d9d1bbc0fb). Task 07’s report records 86 tests passing. That historical count is not evidence for this task. The checklist is supplied separately for Dan to place beside the task directories. Local working-tree changes have not been inspected by the planner.

## 2. Objective and purpose

A worker needs instructions and just enough information to perform its assignment. A generic prompt containing all projects, shared history and every tool can disclose unrelated data and waste the context window. Make the request’s contents, authority boundary and budget observable before a model call.

## 3. Scope of implementation

One immutable application-owned AgentContext, one provider-neutral request builder, a shared permission validation rule and offline tests. The context is a per-call snapshot. The caller chooses relevant data, prompt and grants. No identity service, permission issuer, global role dictionary, task graph, retrieval, persistence, provider SDK, live inference, response decoding or loop.

## 4. What to do

- Separate trusted role instructions from task content. Omit all internal identifiers and permissions from the model-facing structure.
- Advertise only registered tools authorized by the supplied snapshot. Return an empty tool list when appropriate.
- Count the complete proposed request against a context window with reserved output space. Reject overflow without dropping instructions, facts or tools.
- Preserve the dispatcher as the execution authority. Advertising a tool never grants permission.

## 5. How to do it

1. Read the approved contract, checklist and repository instructions. Inspect git status --short, git diff, git diff --cached and untracked files. Search for existing request types, budgets, registry consumers and permission checks. Report overlaps or local conflicts in the understanding report. Stop.
2. After separate approval, recheck the checkout. In tool_registry.py move the existing private permission-string predicate from tool_dispatcher.py. Extract the existing snapshot validation into validate_granted_permissions(granted_permissions: frozenset[str]) -> None. Expose permission_allows(spec: ToolSpec, granted_permissions: frozenset[str]) -> bool for an already validated snapshot. It checks requirement metadata and exact membership only. Document the precondition. Keep existing types and error text.
3. In tool_dispatcher.py retain the local TOOL_REGISTRY reference for P10. Keep exact name checking and registry lookup first. Use the two shared functions in order. Preserve PermissionError on a miss before argument inspection. Leave all later stages and both public dispatcher APIs unchanged.
4. In model_request.py define the section 11 types. Use a frozen, keyword-only dataclass for AgentContext with immutable field types and construction-time checks. Disable generated field-bearing repr. Use TypedDict for request and tool shapes. Require explicit inputs. Do not expose a general dictionary merge.
5. Build a fresh request using only the allowlisted fields in section 11. Validate the snapshot once even for an empty registry. Iterate TOOL_REGISTRY in insertion order. Apply permission_allows before calling any schema factory. For each allowed entry call its schema_factory once and use the fresh schema. Never inspect handler bindings.
6. Call the trusted counter once on the complete candidate after filtering. Apply the section 11 budget rule. Return that candidate only on success. Document counter assumptions, context ownership and downstream reauthorization in the public docstring.
7. Write the tests, inspect changed and newly created files manually, provide Dan the commands and stop for evidence.

## 6. What NOT to do

Do not hardcode create_task, tasks:create or a second registry in production. Do not derive grants from an agent name, role, instructions, schema or model output. No mutable global request, hidden context lookup, prompt interpolation of task text into instructions, implicit truncation, approximate character-to-token ratios or fallback counters. Never invoke a handler, dispatch a call, add framework dependencies or implement Task 09. Preserve earlier tests, reports and local edits. No Git writes, branch changes, CI, installation or deployment.

## 7. Existing files and components to inspect

| Path | Inspect |
|---|---|
| AGENTS.md and applicable nested instructions | Approval, evidence, Git and test restrictions |
| docs/implementation/module-01/checklist.md and task-01/ through task-07/ in that directory | Approved sequence, earlier contracts, reports and unresolved gaps |
| src/moonlight/schemas.py and src/moonlight/tool_registry.py | CreateTaskArgs, schema factory, ToolSpec, permission metadata and read-only registry |
| src/moonlight/tool_dispatcher.py and tests/test_tool_dispatcher.py | Permission checks, exact messages, P01–P12 including P10, D/E/J regressions |
| pyproject.toml, uv.lock and src/moonlight/__init__.py | Python, dependencies and CLI boundary |

If the local checklist is absent, use Dan’s supplied approved revision for inspection. Report missing evidence or conflicting instructions. Never invent a replacement baseline.

## 8. Files expected to be created or modified

All paths start at the Moonlight repository root. Only task-08/ is a new directory. No deletions.

| Directory | File | Owner and action |
|---|---|---|
| docs/implementation/module-01/ | checklist.md | Dan places locked revision 1. Read only until the separate post-report approval below. |
| docs/implementation/module-01/task-08/ | task.md | Dan creates the directory and places this contract. Read only for coding agent. |
| docs/implementation/module-01/task-08/ | task_summary.md | Coding agent creates before code changes, then stops. |
| src/moonlight/ | model_request.py | Coding agent creates after implementation approval. |
| src/moonlight/ | tool_registry.py and tool_dispatcher.py | Coding agent modifies only the shared permission logic after implementation approval. |
| tests/ | test_model_request.py | Coding agent creates after implementation approval. |
| docs/implementation/module-01/task-08/ | task_completed_summary.md | Coding agent creates after evidence review or when blocked. |
| docs/implementation/module-01/ | checklist.md and checklist_completion_summary.md | Coding agent updates both only after creating the report and receiving Dan’s separate explicit documentation approval. If the summary is absent, ask Dan to authorize creation and resolve ownership before writing it. |

The short understanding report needs eleven items. Cover objective, observable behavior, approach, files to modify, files to create, practices, exclusions, tests and Dan’s commands, expected outcomes, concerns and proposed deviations. Explain who supplies authority and why filtering does not replace enforcement. End with **Awaiting Dan’s approval to implement this task.** End the turn. After corrections revise only that summary and stop again.

## 9. Architectural requirements

**Proposed for Dan’s approval.** Use an immutable internal context and an explicit projection into a fresh request. This avoids sending backend metadata to a model. The application supplies a trusted system prompt already selected for the role. No prompt library or persistent agent class is needed yet.

Share the authorization predicate through the existing registry module. Both consumers depend on registry metadata. Neither should depend on the other’s private functions. The execution path rechecks the current grants even if the earlier request advertised the tool. This assignment consumes authority without assigning it.

Use an injected synchronous counter because exact accounting depends on the later model and message format. This creates an enforceable arithmetic contract without claiming live provider accuracy.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- Keep the builder focused. Extract only real duplication. No generic prompt framework or additional service layer.
- Keep imports one-way toward the registry and schemas. Explicitly type every public interface. Use descriptive names, fixed errors and no unexplained limits.
- Preserve current API behavior, CLI, styles and dependencies. Explain trust boundaries and counting assumptions in docstrings. Remove unused imports and avoid unrelated formatting.
- Use least privilege, no secrets, no raw input logging and no client-controlled policy. Never turn instructions embedded in facts into system text.
- Test real registry and schema behavior. Use a deterministic local counter without mocking the builder. Never weaken earlier assertions.
- Protect tracked and untracked edits. Review each changed line. Explain material deviations and wait for approval before changing scope or architecture.

## 11. Required inputs and outputs

Proposed signature only

```python
def build_model_request(
    context: AgentContext,
    *,
    granted_permissions: frozenset[str],
    context_window_tokens: int,
    reserved_output_tokens: int,
    count_tokens: Callable[[ModelRequest], int],
) -> ModelRequest
```

AgentContext requires the following keyword-only fields. No defaults or extra fields.

| Fields | Type and rule | Destination |
|---|---|---|
| project_id, task_id, agent_id | Exact nonblank str each | Internal only |
| role, system_prompt | Exact nonblank str each, selected by trusted application code | Separate role and system fields |
| objective, assignment | Exact nonblank str each | Task data only |
| facts | Exact tuple of nonblank plain strings, empty tuple allowed | Fresh list in task data |

Use strip only to detect blank text. Preserve accepted text verbatim. No field may supply authority. Limits and grants are separate trusted call parameters.

ModelRequest has exactly system, role, task and tools. System and role are strings. TaskData has exactly objective, assignment and facts. The tools list contains fresh ToolDefinition dictionaries with only name, description and input_schema from the registry. No identity, raw grants, callable, schema factory, internal budget, message history or unrelated data may be copied. This is an internal schema. The role field describes the worker and is not a provider message role.

Example with empty grants

```json
{"system":"Review only the supplied facts.","role":"reviewer","task":{"objective":"Check the change","assignment":"Identify missing evidence","facts":["No test output supplied"]},"tools":[]}
```

Require exact positive integers for both limits, excluding booleans, with reserve strictly below window. The trusted counter is read-only, includes framing, instructions, role, task data and tool schemas, and returns an exact positive integer. Accept input_tokens + reserved_output_tokens ≤ context_window_tokens. Reject one token over. Count before returning. A later adapter must account for the actual provider representation. No live token guarantee here.

## 12. Dependencies and integration requirements

Python ≥3.11, existing uv workflow, Pydantic 2.14.4 and pydantic-core 2.50.5 in the inspected lock. Use standard-library dataclasses and typing with current project types. No package, lock, configuration, database, migration, network, credentials or provider changes. Task 09 will consume this request. No integration caller in this task.

Reference for the immutable container decision is [Python 3.11 dataclasses](https://docs.python.org/3.11/library/dataclasses.html#frozen-instances). The request fields and budget policy are Moonlight design choices.

## 13. Error handling requirements

- Missing, unknown or incorrectly bound arguments use Python TypeError. At context construction reject wrong field types with TypeError and blank text with ValueError. Use “Invalid agent context” for explicit guards.
- At build time check exact AgentContext type first, then limit types, ranges, counter callability and grants. Use TypeError for incorrect types, ValueError for ranges, “Invalid token budget” for limits and “Invalid token counter” for a noncallable.
- Preserve the existing “Invalid granted permissions” TypeError and “Invalid tool permission configuration” RuntimeError. A well-formed missing grant excludes that tool. Dispatch still denies it.
- Propagate schema factory and trusted counter exceptions unchanged to the internal caller. Never return a partial request, log inputs or retry. Wrong count type raises TypeError, nonpositive count raises ValueError, both with “Invalid token count”. Overflow raises ValueError with “Context window exceeded”.

## 14. Security requirements

Only backend code constructs context and supplies policy. A frozen container is not authentication. Upstream code must scope facts and choose the correct role prompt. The builder cannot detect secrets embedded in permitted text. Do not claim full prompt-injection protection. Keep task text separate from instructions and reject unknown controls. Do not feed raw internal errors to models. No output may contain a grant list or hidden identifiers added by the builder.

## 15. Testing instructions

**Coding agent writes tests only. Dan executes them.** Use unittest, one test method per ID in test_model_request.py and subTest for variants. Use local fixture strings and a recording counter. All cases are offline. Keep prior test files unchanged.

| ID | How to test | Expected result |
|---|---|---|
| M01 | Build the example with an empty tuple of facts and no grants. | Exact four-key request, empty facts and tools, one count. |
| M02 | Build with tasks:create using the real registry. Compare against the live factory. | One create_task definition with exactly three approved keys and matching schema. |
| M03 | Try unrelated, wildcard, case-altered and empty grants, then an exact grant plus another. | Only exact membership advertises the tool. |
| M04 | Pass None, mutable set, blank member, mixed non-string member and string subclass grants. | Existing TypeError, zero counter calls. |
| M05 | Use distinct IDs, private sentinels, role prompts and facts across two contexts. | Each request contains only its assigned public fields. No internal ID, unrelated fact or grant metadata. |
| M06 | Put fake system instructions and permission text inside facts and assignment. | Text stays verbatim in task data. System and visible tools remain unchanged. |
| M07 | Omit a field, add a grants field, pass a dict as context, try blank strings, invalid facts and wrong types. | Binding or explicit validation errors from section 13. No candidate returned. |
| M08 | Reassign a frozen field, then mutate returned facts and nested schema. Build again. | FrozenInstanceError on reassignment. Fresh request and registry unaffected. |
| M09 | Try zero, negative, bool, float, equal or excessive reserve and a noncallable counter. | Expected type or range failures before counting. |
| M10 | Use window 100, reserve 20, counts 79, 80 and 81. | First two accepted, last rejected without truncation. Exactly one count each. |
| M11 | Record the candidate seen by the counter for an allowed and denied request. Price the schema so only the allowed one exceeds budget. | Full task, role and instructions always counted. Schema counted only when visible. |
| M12 | Return True, None, float, zero and negative counts, then raise a sentinel exception. | Correct type or value error, or identical original exception. No retries. |
| M13 | Build with grants and then dispatch the advertised tool with empty current grants and a local recording handler. | Existing result API returns TOOL_UNAVAILABLE. Zero handler invocations. |
| M14 | Interleave repeated builds for two roles with different grants, budgets and identical task text. | Stable independent results. No inherited policy, request objects or counter state. |

Inspect factory exception propagation and denied-tool filtering order manually. No new registry patch or artificial production hook. Existing P10 covers malformed metadata on the raw path. The builder is synchronous with no per-call shared state. J/D/P/E regressions cover existing dispatch behavior. No new database, authentication, network or concurrent write path. No timing claims.

Dan runs these from the repository root in WSL with uv and the locked environment. Capture immediate exit codes.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_model_request.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expected on the reviewed baseline are 14 focused and 100 total passing with exit 0 and no skips, failures or errors. Record revision and file fingerprints. Request actual test IDs, counts, exits and sanitized failures. Say **Awaiting Dan’s test results** and stop. Reconcile test discovery drift and require fresh evidence after affected changes.

## 16. Expected results and gains

The same registered tool can appear for an authorized worker and remain hidden for a reviewer. The complete request fits the supplied counter’s budget or fails before inference. Future callers can reuse this request without placing internal authority in model context.

## 17. Acceptance criteria

| Criterion | Evidence |
|---|---|
| A. Exact scoped context and separation of instructions | M01, M05–M08, M14 and field inspection |
| B. Tool visibility matches grants without replacing enforcement | M02–M04, M13 and earlier permission tests |
| C. Complete request counted once and overflow rejected | M09–M12 and inspection of failure ordering |
| D. No regressions or unauthorized scope | Full evidence from Dan, reviewed diff and approval records |

## 18. Completion checklist

- [ ] Confirm separate approval of this contract and the latest understanding report before implementation.
- [ ] Review authorized tracked and untracked changes. Verify A–D against Dan’s results and identify inspection-only cases.
- [ ] Create docs/implementation/module-01/task-08/task_completed_summary.md first. Record implementation, behavior, file changes and reasons, acceptance evidence, revisions, commands, counts, exits, edge cases, security, regressions, deviations and approvals, limitations, bugs, unverified behavior and debt.
- [ ] Use exactly one evidence-supported status from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required verification prevents completion.
- [ ] After writing the report, ask Dan explicitly for permission to update docs/implementation/module-01/checklist.md and docs/implementation/module-01/checklist_completion_summary.md. Stop and wait. No earlier changes to either document. Documentation approval does not imply task acceptance.
- [ ] Only after approval, if either document omits earlier tasks, inspect Section 18 of each relevant docs/implementation/module-01/task-01/task.md through task-07/task.md and compare with the sibling task_completed_summary.md and Dan’s actual approvals and acceptance decisions.
- [ ] Identify missing reports, conflicting evidence or uncertain ownership and ask Dan for clarification before recording affected outcomes. Never infer acceptance, invent approvals or mark unverified work complete.
- [ ] When authorized, update both records accurately with outcomes, status and approval history. Preserve earlier decisions. Do not alter the locked scope or declare final module completion. The planner owns final module closeout.
- [ ] Stop. Do not begin Task 09.

## 19. Known constraints and assumptions

The envelope fields, explicit trusted prompt, shared permission functions, injected counter and strict overflow rejection are proposed decisions for contract review. Per-agent permission assignment, prerequisite task readiness and a later execution context with run limits remain outside this task. No future assignment is authorized by mentioning it here.
