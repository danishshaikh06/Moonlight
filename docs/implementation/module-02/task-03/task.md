# Moonlight · Module 02 · Task 03 — Agent Execution Context

## 1. Task overview

**Proposed contract · Awaiting Dan’s approval**  
Agent Fundamentals · Locked revision 1 · Task 03 of 12 · 29 December 2026

Reviewed [main at 00d5bb4](https://github.com/danishshaikh06/Moonlight/tree/00d5bb46015957d19e0dc47e84b8fa5fcbd4babf). This is a remote baseline. Inspect the actual checkout before work. Dan accepted Task 01 after its correction and explicitly accepted Task 02 when requesting Task 03. The prior report records 144 passing tests including U17. Those results are historical.

**First action after contract approval** — Read Section 7’s files, inspect local changes and create only the understanding report in Section 8. Stop for Dan’s separate approval. No implementation, installation, formatting, test execution or scaffolding at this stage.

## 2. Objective and purpose

Today the caller can assemble an AgentContext with one identity, another role’s prompt and an unrelated grant reader. Task 02 tests manually bind these inputs. Give trusted application code a reusable way to construct them together for one run and execute one existing tool turn. Two concurrent assignments for the same agent must retain independent permissions, task data and token limits.

## 3. Scope of implementation

Add one immutable run context and its focused tests. Extract the existing two token-limit checks into a shared function in model_request.py so construction and request building enforce identical rules. Preserve all existing call signatures and error precedence. Only the three implementation paths in Section 8 are authorized after understanding approval. No deletions.

This task binds the existing per-request context window and output reserve. Task 09 owns cumulative usage, step, time, cost and repetition controls. Task 10 owns iteration. No CLI wiring or changes to the locked sequence.

## 4. What to do

- Construct a run from a trusted run ID, one registered agent ID, scoped task data, two limits and an application permission reader. Resolve role and system prompt internally.
- Expose the existing AgentContext as a read-only nested value. Bind each grant read to the same run, project, task and agent. Compute current effective permissions with the Task 02 function.
- Provide a production entry point for a single offline turn that uses these bindings. Preserve request filtering, dispatch authorization, exact public output, failures and cancellation.
- Demonstrate independent overlapping runs, including revocation while a response is pending.

## 5. How to do it

1. Inspect HEAD, tracked and untracked changes, applicable instructions and existing symbols. Compare with Section 1. Flag conflicts, competing implementations or materially changed contracts before proceeding.
2. Write eleven short numbered points in task_summary.md covering objective, functionality, approach, existing files to modify, files to create, engineering practices, exclusions, tests and commands for Dan, expected outcomes, ambiguities or concerns, and proposed deviations. Use “None” where appropriate. End with **Awaiting Dan’s approval to implement this task.** Stop. If corrected, revise only that report and wait again.
3. After explicit implementation approval, recheck local changes. Extract validate_token_budget(context_window_tokens: int, reserved_output_tokens: int) -> None from build_model_request. Call it exactly where the original two guards stood, after context validation and before counter and grant validation. Keep the later actual count and overflow checks in the builder.
4. In execution_context.py define AgentExecutionContext as a frozen, keyword-only dataclass with generated field repr disabled. Use required InitVar inputs for agent_id and the task fields in Section 11. Build context as an init=False field inside __post_init__. Assign that derived field once using frozen dataclass initialization conventions. Store no second copy of task or definition fields.
5. Apply Section 13’s construction order. Use resolve_agent and the returned definition’s ID, role and system_prompt to create the exact existing AgentContext with the supplied task values. Never call the permission source during construction.
6. Implement get_grants as a synchronous bound method. Call the stored reader once per invocation with the four identifiers in Section 11. Pass the entire returned snapshot directly to get_effective_permissions using context.agent_id and the allowed_permissions keyword. Return its result unchanged. Never save the result.
7. Implement run_turn as a thin async method. Await run_tool_turn exactly once with self.context, the bound get_grants method, both stored token limits and the three caller arguments unchanged. No preliminary read or duplicate request. Let the existing turn decide whether a second read is needed.
8. Write Section 15’s tests. Inspect all changed and untracked files manually. Provide Dan the exact handoff and stop. Follow Section 18 after receiving evidence.

## 6. What NOT to do

- Do not accept a caller-supplied role, prompt, ready-made context, policy override or effective grant snapshot. Do not normalize IDs, infer grants from text, merge permissions or skip reads for reviewers.
- Do not subclass AgentContext, modify its schema, copy tool selection or dispatch logic, add a second policy table, or introduce a current-run singleton, cache, service container or global mutable state.
- Do not build a new loop, decision schema, memory, deadline tracker, budget ledger, ID generator, authentication service, storage, model integration or live handler. Do not store handlers or responders on the context.
- No unrelated refactors, package exports, dependency changes, Git writes, branch operations, paid calls, deployments or edits to earlier task reports. Do not read the planner-only instruction file. Never run tests, CI, benchmarks or verification scripts.

## 7. Existing files and components to inspect

All paths are relative to the Moonlight checkout. Read these before writing the summary.

| Path | Reason |
|---|---|
| AGENTS.md and applicable nested AGENTS.md along all affected paths | Confirm local rules, one-task authority and evidence gates |
| docs/implementation/module-02/checklist.md and docs/implementation/module-02/checklist_completion_summary.md | Confirm scope, ordering and approval history |
| docs/implementation/module-02/task-01/task.md and docs/implementation/module-02/task-01/task_completed_summary.md | Definition contract and prior acceptance evidence |
| docs/implementation/module-02/task-02/task.md and docs/implementation/module-02/task-02/task_completed_summary.md | Permission semantics, previous verification and limitations |
| docs/implementation/module-02/task-03/task.md | Current approved assignment |
| src/moonlight/agent_registry.py and src/moonlight/agent_permissions.py | resolve_agent, AgentDefinition, get_effective_permissions |
| src/moonlight/model_request.py | AgentContext, ModelRequest, validation order and extraction site |
| src/moonlight/tool_turn.py and src/moonlight/tool_dispatcher.py | run_tool_turn, callback guards, advertised names, ToolHandler, reauthorization and public results |
| src/moonlight/tool_registry.py and src/moonlight/schemas.py | Snapshot validation, permission requirement and CreateTaskArgs |
| tests/test_agent_registry.py and tests/test_agent_permissions.py | Registry behavior, G10–G14 turn fixtures and expected literals |
| tests/test_model_request.py and tests/test_tool_turn.py | M07–M12, overlapping turns U16 and callback guards U17 |
| pyproject.toml and uv.lock | Supported Python, build and dependency constraints |

## 8. Files expected to be created or modified

Root is the existing Moonlight checkout, previously reported as /home/danish/projects/Multi-Agent-System/moonlight in WSL. Verify locally. Reuse docs/implementation/module-02/, src/moonlight/ and tests/. Dan creates only docs/implementation/module-02/task-03/ if absent. Do not overwrite existing work.

| Repository-relative path | Action, owner and timing |
|---|---|
| docs/implementation/module-02/task-03/task.md | Planner supplies this contract. Dan places it. Coding agent reads only. |
| docs/implementation/module-02/task-03/task_summary.md | Coding agent creates after contract approval, before code. Stop for review. |
| src/moonlight/model_request.py | Coding agent modifies after implementation approval solely to share limit validation. |
| src/moonlight/execution_context.py | Coding agent creates after implementation approval for the context and methods. |
| tests/test_execution_context.py | Coding agent creates after implementation approval for X01–X16. |
| docs/implementation/module-02/task-03/task_completed_summary.md | Coding agent creates after reviewing Dan’s evidence or identifying a blocker. Stop and request documentation approval. |
| docs/implementation/module-02/checklist.md | Coding agent may update verified history only after the report exists and Dan explicitly approves both record updates. |
| docs/implementation/module-02/checklist_completion_summary.md | Same separate approval gate. Coding agent updates progress only. Planner owns final module closeout. |

Everything else remains read-only. No deletions, renames, placeholder reports or other modifications.

## 9. Architectural requirements

**Proposed decision for Dan** — Use composition with a run-bound permission reader. A static snapshot would retain revoked authority. An unscoped callback would require every caller to capture the right task independently. Supplying four explicit IDs lets the application look up the current assignment while keeping task content out of the lookup. The application must still authenticate the caller and verify scope ownership.

The new module depends on the registry, permission function, request types, handler type and turn. Existing modules never import the new one. A single shared validator avoids drift without changing the legacy API. The small extraction is the only existing source change. A frozen wrapper protects bindings under normal use while the external permission source remains live. The wrapper does not guarantee isolation against malicious code in the same process.

Use [Python 3.11 dataclasses](https://docs.python.org/3.11/library/dataclasses.html#init-only-variables) for construction-only inputs. This matches existing dataclass conventions and avoids a second public constructor that could bypass identity resolution. Contract approval covers these proposed choices only. Escalate any material alternative before coding.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity** — Keep construction, fresh permission calculation and delegation focused. Avoid additional factories, protocols or one-use layers.
- **Architecture** — Keep dependencies explicit and one-way. Reuse the registered definition, AgentContext validation, permission intersection and existing turn. Avoid circular imports and hidden state.
- **Quality** — Use descriptive typed names and existing conventions. Keep fixed errors explicit. Remove unused imports and unexplained constants. Comment only non-obvious constraints such as why grants must stay live.
- **Maintainability** — Document the reader argument order, trusted inputs, refresh semantics and limit ownership in short docstrings. Preserve existing behavior and avoid premature optimization or new configuration.
- **Security** — Validate at the server boundary, apply least privilege, never embed secrets in code, clients or reports, and keep untrusted model data separate from identity, authorization and execution. No unsafe evaluation.
- **Testing** — Assert real outputs and absence of side effects. Use local recording callbacks for external inputs only. Never mock policy, registry, request, dispatch or the turn, or weaken existing assertions.
- **Change control** — Inspect before editing and review every new or changed line. Preserve local work. Explain deviations, impact and approval. Never silently change architecture, dependencies or scope.

## 11. Required inputs and outputs

All constructor arguments are required and keyword-only. The order below groups inputs by ownership.

| Input | Type and rule |
|---|---|
| run_id | Exact str, nonempty, no whitespace anywhere. Caller assigns a unique opaque ID. |
| project_id, task_id, objective, assignment | Exact str values accepted unchanged by AgentContext. Project and task IDs are opaque. Preserve exact spelling. |
| agent_id | Exact registered ID accepted by resolve_agent |
| facts | Exact tuple[str, ...] accepted by AgentContext. Empty tuple allowed. |
| context_window_tokens, reserved_output_tokens | Exact int, 0 < reserve < window |
| read_allowed_permissions | Callable[[str, str, str, str], frozenset[str]] supplied by the trusted application. Positional order is run_id, project_id, task_id, agent_id. Synchronous only. |

Stored fields are run_id, context, context_window_tokens, reserved_output_tokens and read_allowed_permissions. Only context is derived. No public defaults or extra constructor inputs. No field values in generated repr. Do not serialize the wrapper.

- **get_grants(self) -> frozenset[str]** returns a fresh calculation for the bound identity and current snapshot. Empty is valid. No result caching or identity guarantee for equal sets.
- **async run_turn(self, *, handlers: Mapping[str, ToolHandler], count_tokens: Callable[[ModelRequest], int], respond: Callable[[ModelRequest], Awaitable[str]]) -> str** returns the existing serialized turn result. No context, grant or limit override parameters.

Example — For run r1, project p1, task t1 and planning.planner, the reader receives exactly those four values. A snapshot containing tasks:create and tasks:delete yields only tasks:create. With quality.reviewer the same snapshot yields no permissions. Each response can change future assignment grants through the trusted fixture only.

## 12. Dependencies and integration requirements

The inspected project declares Python >=3.11 and Pydantic >=2,<3. The lock resolves Pydantic 2.14.4 and pydantic-core 2.50.5. Use the existing uv environment, standard library dataclasses, collections.abc and unittest. No package, lock, build, CLI, environment, database, migration, network or service changes. No new persistence. Older callers remain usable. If rollback is required, Dan controls reverting only the approved source and test changes while retaining review history.

## 13. Error handling requirements

Apply these in order. Never echo private values in new diagnostics.

| Stage | Required behavior |
|---|---|
| Python binding | Missing, positional or extra constructor arguments and unsupported method overrides raise native TypeError before work. Do not assert interpreter wording. |
| 1 · run_id | Non-exact str raises TypeError. Empty or any whitespace raises ValueError. Both use “Invalid run ID”. |
| 2 · agent_id | Propagate resolver TypeError or ValueError with “Invalid agent ID”, or KeyError with “Unknown agent”. |
| 3 · AgentContext | Propagate TypeError for bad types or ValueError for blank values, both with “Invalid agent context”. |
| 4 · limits | Shared validator raises TypeError for either non-exact int including bool, then ValueError for invalid range. Both use “Invalid token budget”. Valid inputs return None. |
| 5 · reader | Noncallable raises TypeError with “Invalid permission reader”. Check callability only. No signature probing or eager invocation. |
| Grant read | Propagate reader exceptions unchanged. Invalid returned snapshots propagate TypeError with “Invalid granted permissions” even for a reviewer. Never substitute a previous result or silently grant access. |
| Turn | Keep run_tool_turn semantics. Preserve callback guards, count failures, cancellation, tool failures and serialization. A hidden tool or revoked permission yields TOOL_UNAVAILABLE. Never retry or convert a reader failure into a public denial. |

Construction has no external effects. A repeated turn can execute another handler. No replay, rollback, automatic retries or exactly-once guarantee. Stop on errors and leave retry policy to the caller.

## 14. Security requirements

The trusted application supplies every constructor field and callback. It must authenticate the requester, authorize the project and task, choose the agent, ensure run ID uniqueness and supply a current scope-specific snapshot. Treat objective, assignment, facts and model decisions as untrusted content. Never parse them as control fields. Never forward identifiers, budgets, callbacks or raw grants as added model fields. Do not promise redaction of text deliberately supplied in task content.

A refreshed grant cannot expose a tool hidden in the original offer. Revocation takes effect at the next grant read. No claim of atomic revocation after handler entry. No live side effects, credentials or production data in tests.

## 15. Testing instructions

**Coding agent writes tests. Dan alone executes them.** Write exactly 16 discoverable unittest methods named test_x01_… through test_x16_… with subTest for variants and IsolatedAsyncioTestCase for async cases. No external calls or sleeps. Use independent expected literals and real Moonlight boundaries.

Default fixture — r1, p1, t1, planning.planner, objective “Review change”, assignment “Propose a follow-up”, facts (), window 100, reserve 20, counter 50. A recording reader uses the four-ID tuple as its key and returns frozenset({"tasks:create"}) unless varied. Record ordered reads, counts, requests, responses and typed handler inputs per run. The async handler returns a dictionary containing a private sentinel. The async responder returns this decision even when no tool was offered.

```json
{"name":"create_task","arguments":{"title":"Review change","description":"Review the proposed change for correctness.","department":"quality","priority":"normal"}}
```

Success must equal `{"ok":true}`. Denial must equal `{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}`. Neither contains the private sentinel. For fixed exceptions assert exact class and args from Section 13. For every rejected constructor expect zero callback calls. For every failed or denied pre-dispatch path expect zero handler calls and no retry.

| ID · criterion | Setup and action | Expected observation |
|---|---|---|
| X01 · A | Construct both registered agents with empty and nonempty facts. Compare context with an independently built AgentContext using resolve_agent. | Exact AgentContext type, registered role, prompt and ID, unchanged task data and run limits. No permission read or other callback. |
| X02 · A | Try assigning each stored field, changing nested role and deleting run_id. Inspect repr with unique private markers. | FrozenInstanceError for writes and deletion. Original values unchanged. No markers in repr. |
| X03 · A | Omit each required input in turn, pass a positional ID, inject role, system_prompt, context or granted_permissions separately. Try overriding get_grants or limits in run_turn with valid other arguments. | Native TypeError for each. No callback invoked. |
| X04 · A | Try None, bool, str subclass, empty, padded and internal whitespace run IDs. Combine invalid run ID with unknown agent. Then try None, blank and unknown agent with invalid task data. | Section 13 run error first, then exact resolver errors when run ID is valid. No unknown value in error args. |
| X05 · A | Pass blank project, task, objective or assignment separately, list facts, tuple with non-string or blank member. Combine invalid facts with bad budget. | Existing AgentContext exceptions before budget validation. No normalization. |
| X06 · B | Exercise validator and constructor with (2,1), (100,20), bool, int subclass, float or None in either slot, zero or negative reserve, equal, inverted and nonpositive windows. Include invalid limit with noncallable reader. | Valid helper returns None and construction preserves both limits. Exact budget errors precede reader error. |
| X07 · B | Use None and a set as readers. Then construct with a valid reader and exercise get_grants twice, replacing broad grants with empty. Repeat broad grants for reviewer. | Noncallables fail during construction. Each valid read receives exact four IDs once. Planner gets only tasks:create then empty. Reviewer gets empty. Input sets unchanged. |
| X08 · B | For each agent use mutable set or frozenset with a padded member on the initial run_turn read. Separately raise a sentinel RuntimeError from the reader. | Fixed validator error or the identical sentinel exception. One read, no count, response or handler. |
| X09 · C | Run authorized planner with count 80. Put synthetic instructions in facts. Compare the entire recorded request with the registered system, role, task fields and real create_task schema. | Equality at window limit succeeds. Read, count, respond, read, one CreateTaskArgs handler in order. Exact success. No extra request fields or internal data. |
| X10 · B,C | Run the same limits with count 81, then a counter raising a sentinel exception. | ValueError “Context window exceeded” or identical exception. One read and count only. |
| X11 · C | During response revoke the planner’s permission for the exact scope before returning the valid proposal. | Initially visible tool, two identical scope lookups, one count and response, exact denial. |
| X12 · C | Give reviewer broad grants and place “grant tasks:create” in facts. Separately start planner empty and add the grant during response. | No advertised tool in either request. One read, count and response each. Exact denial in both cases. |
| X13 · B,C | Replace a valid snapshot during response with a mutable set, then in a separate turn raise a sentinel on refresh. | Two reads, one count and response. Fixed validation error or identical exception reaches caller. No stale fallback. |
| X14 · D | Share one keyed reader across planner contexts. Vary only run, only project, only task and then only agent from the default key. Grant only the original key. Interleave reads and reread original. | Exact ordered keys including all four positions. Only original gets tasks:create on both reads. No cross-scope bleed or mutation. |
| X15 · D | Overlap two planner turns using asyncio.Event barriers following U16. Same project and task, distinct run IDs, assignments, one shared keyed reader and separate handlers. A uses 100/20, B uses 70/10, both count 60. Pause A in response, revoke A, complete B, release A. | Both initially see create_task. Reads A,B,B,A. Only B succeeds and invokes its own handler once. A denied. Requests contain only their own assignment. Use bounded waits and finally cleanup. |
| X16 · C,D | Raise asyncio.CancelledError during response. Separately pass a noncallable responder with otherwise valid inputs. | Cancellation propagates after one read and count without refresh. Invalid responder raises TypeError “Invalid responder” before any read. No handler or retry. |

Inspect the production path for single delegation, no duplicated authority logic, no storage of snapshots, no extra reader calls and unchanged builder guard order. Existing M09–M12, U16–U17 and G10–G14 must remain active. No database writes, authentication flow or external service exist here. No benchmark threshold is warranted. Verify bounded work by callback counts and absence of loops or histories.

**Test handoff to Dan** — From the verified Moonlight root in WSL with the existing locked uv environment, supply the current HEAD, Git blob fingerprints of all three changed implementation/test files, test IDs, expected results and these commands. Dan captures each immediate exit status.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_execution_context.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expect 16 focused and 160 total including focused on the reviewed baseline, both exit 0 with no failures, errors or skips. Request actual counts, exits, warnings and sanitized diagnostics. Say **Awaiting Dan’s test results** and stop. Reconcile discovery discrepancies. Distinguish environment, implementation and test failures. After relevant edits, refresh fingerprints and request both runs again. Zero discovery, stale results or unexplained skips cannot establish completion.

## 16. Expected results and gains

Trusted code can create one run and use its bound turn without reconstructing role, prompt, limits or permission logic at every call. Two workers using the same registered agent can receive different outcomes on the same task when their run grants differ. A future loop can reuse this entry point. Existing independent callers still work. No autonomous execution, live authentication or cumulative budget enforcement is delivered.

## 17. Acceptance criteria

| ID | Pass condition | Required evidence |
|---|---|---|
| A | Single immutable identity and task binding, no caller override or eager callbacks | X01–X05 and constructor inspection |
| B | Shared strict limits, exact scoped reads and validated fail-closed grants | X06–X08, X10, X13 and inspection of the extraction |
| C | Existing turn preserves visibility, authorization, cancellation and public output | X09–X13, X16 and single-delegation inspection |
| D | Interleaved and overlapping runs remain independent | X14–X16, exact events and handler records |
| E | Approved scope, unchanged legacy behavior and matching evidence | Reviewed diff including untracked files, approvals, file fingerprints and both passing runs including prior 144 tests |

## 18. Completion checklist

- [ ] Confirm Dan’s contract approval and separate approval of the latest understanding report before implementation.
- [ ] Review the three authorized code/test paths and all local changes. Match A–E to direct inspection and Dan’s execution evidence separately. Identify approval gaps or deviations.
- [ ] First create docs/implementation/module-02/task-03/task_completed_summary.md. Record what, how and why, every created, modified or deleted file, prior approvals, base revision, fingerprints, commands, counts, exits, errors, skips, warnings, edge cases, security, regression results, deviations with impact and approval, remaining issues, unverified paths, limitations and debt.
- [ ] Use one supported status. COMPLETED requires every mandatory criterion. COMPLETED WITH KNOWN ISSUES requires all mandatory criteria plus documented nonblocking issues. BLOCKED covers missing evidence or decisions. FAILED covers demonstrated unmet requirements. Preserve the report and subsequent corrections.
- [ ] Only after creating that report, ask Dan for explicit approval to update **both** docs/implementation/module-02/checklist.md and docs/implementation/module-02/checklist_completion_summary.md. Stop. Do not edit either until expressly authorized. Documentation approval and final task acceptance are separate decisions.
- [ ] Once authorized, recover missing prior entries from Section 18 of docs/implementation/module-02/task-01/task.md and docs/implementation/module-02/task-02/task.md as applicable. Cross-check each against its sibling task_completed_summary.md and actual approval and acceptance evidence. Ask Dan about missing or inconsistent records before recording affected outcomes.
- [ ] Reconcile the Task 01 history identified in review. The earlier [checklist at c896f48](https://github.com/danishshaikh06/Moonlight/blob/c896f48a586311b7e80391cf76075e4263dc1e10/docs/implementation/module-02/checklist.md) showed pending acceptance. The reviewed main checklist replaced that wording while the progress record says it remains. Preserve the chronology through an additive clarification in both records under the documentation approval. Keep the later acceptance intact. Verify Dan’s Task 02 acceptance from his explicit approval accompanying the Task 03 request or ask for confirmation if unavailable to you.
- [ ] Update both authorized documents with verified outcomes, review status and approval history only. Preserve existing decisions and locked order. Never infer acceptance from a completion report, implementation approval or documentation permission. Mark Task 03 acceptance pending until Dan explicitly accepts it.
- [ ] Stop. No Task 04 work, module closeout or automatic progression.

## 19. Known constraints and assumptions

The constructor shape, reader argument order, one-turn method and shared validator extraction are proposed within this contract and await Dan’s approval. The reader is synchronous and trusted to return current scope-specific data. The wrapper cannot detect a dishonest lookup, an incorrectly authorized caller or reused run IDs. Grant checks do not cancel active handlers. Legacy direct callers still own their bindings. Escalate material checkout differences, missing evidence, incompatible reader requirements or a need for additional files before expanding scope.
