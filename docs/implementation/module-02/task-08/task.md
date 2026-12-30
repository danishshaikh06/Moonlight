# Moonlight · Module 02 · Task 08 — Long-Term Memory Boundary

**PROPOSED · Contract revision 1 · 30 December 2026**

## 1. Task overview

Agent Fundamentals, Task 08 of 12, locked checklist revision 1. Depends on accepted Tasks 03 and 07. Dan’s approval of this proposal permits only the understanding report. Implementation requires a separate decision.

Inspected clean local main at `2de114763d81233b97d241d58e4ac3dfc7f79587`. Both Module 02 records confirm Task 07 acceptance after its report. The Task 07 source and test blob IDs match that report. Historical evidence records 230 passing tests. No cross-run store, Task 08 directory, nested instructions or failure log found. No new test results claimed.

## 2. Objective and purpose

A second assignment should benefit from a reviewed project convention without inheriting another run’s actions or authority. Let trusted application code explicitly share facts across runs for the same project and registered agent. A later loop can opt in when building its next request.

## 3. Scope of implementation

One synchronous, application-owned, in-process store per project and agent, one optional keyword on ShortTermMemory.build_request and one unittest module. Support approved additions, withdrawal, immutable reads and request projection. Preserve every existing call without the new argument. No deletions.

## 4. What to do

Demonstrate a planner recording an approved authentication convention in run A. A new task in run B can include it alongside B’s own facts, progress and recent observations. A different project or agent cannot read, write, withdraw or project through that store. Withdrawal affects the next read. A new store starts empty even with identical scope.

## 5. How to do it

1. Read AGENTS.md, the entire approved contract, applicable nested rules and Section 7 evidence. Inspect status, untracked paths and both staged and unstaged diffs read-only, excluding the reserved planner file per AGENTS.md. Protect pre-existing changes. Pause for conflicting instructions, changed interfaces or material baseline differences.
2. Write only Section 8’s understanding report. Use the eleven AGENTS.md headings covering task and objective, behavior, sequence, exact existing and new paths with reasons, practices, exclusions, tests and commands, acceptance, risks and deviations. Use “None” where applicable. End with **Awaiting Dan’s approval to implement this task.** End the turn even after a revision.
3. After Dan separately approves implementation against the latest report, recheck the tree. Define Section 11 limits and LongTermMemory. Capture only the two scope strings from execution.context. Keep private instance state with an initially empty tuple of facts. Centralize scope and fact validation.
4. Implement reads and validated updates in Section 13 order. Prepare the replacement tuple before publishing it. Never retain the source execution, permission reader, plan, request, approval payload or tool output.
5. Extend only ShortTermMemory.build_request and necessary imports and documentation. After existing argument checks, obtain one scoped snapshot using its bound execution when opted in. Insert Section 11 facts into the existing fresh list. Preserve the remaining Task 07 path, including dataclasses.replace on AgentContext, one grant read and one complete request count.
6. Write Section 15 tests. Review all tracked and untracked changes against this contract, record candidate identities and follow Section 18. Pause for renewed approval before material changes.

## 6. What NOT to do

No automatic promotion of history, model decisions, task facts, instructions, results or completed steps. No memory tool, global cache, separate ID overrides, wildcard scope, string normalization, similarity search, automatic eviction, hidden retries, persistence, new permissions, loop, cumulative accounting, CLI changes or live calls. Do not rebuild request assembly or modify earlier tests.

## 7. Existing files and components to inspect

Read-only unless listed for modification in Section 8. Paths below are relative to the repository root.

- `AGENTS.md`, applicable nested instructions and `docs/failure-log.md` if present govern work and earlier failure prevention.
- `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md` establish sequence and later acceptance decisions. Read `task.md` and `task_completed_summary.md` in both `docs/implementation/module-02/task-03/` and `docs/implementation/module-02/task-07/` for trusted scope, callback and history constraints. Earlier paths predate the package reorganization.
- `src/moonlight/runtime/execution_context.py` defines AgentExecutionContext, its inner context and get_grants. `src/moonlight/agents/agent_registry.py` and `src/moonlight/agents/agent_permissions.py` define registered IDs and policy ceilings.
- `src/moonlight/runtime/short_term_memory.py` owns record_tool, progress and build_request. `src/moonlight/protocol/model_request.py` owns AgentContext, ModelRequest and build_model_request. Preserve token and tool checks.
- `src/moonlight/protocol/execution_plan.py`, `src/moonlight/runtime/dependency_evaluation.py` and `src/moonlight/tools/tool_dispatcher.py` supply real plans, progress and public outcome serialization for integration.
- `tests/runtime/test_execution_context.py` and `tests/runtime/test_short_term_memory.py` show existing unittest fixtures, callback recording, isolation and invalid-input conventions.
- `.python-version`, `pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml`, `scripts/check.sh` and `scripts/run_tests.py` establish pins, checks and discovery.

## 8. Files expected to be created or modified

Root `/home/danish/projects/Multi-Agent-System/moonlight`. Dan creates **NEW FOLDER** `docs/implementation/module-02/task-08/` for this contract and its two successive reports. All other parents exist. Reuse package markers unchanged. No moves, renames, other folders or deletions.

| Order and owner | Path and action | Responsibility, consumer and verification |
|---|---|---|
| 0 · Dan, on approval | `docs/implementation/module-02/task-08/task.md` create in new folder | Place this planner contract for coding and review. Compare approved revision |
| 1 · Coding agent, understanding | `docs/implementation/module-02/task-08/task_summary.md` create in new folder | Map contract to checkout for planner review and Dan’s approval |
| 2 · Coding agent, after implementation approval | `src/moonlight/runtime/long_term_memory.py` create, existing folder | Limits and LongTermMemory methods using AgentExecutionContext, consumed by trusted caller and request path. K01–K16 |
| 3 · Same approval and owner | `src/moonlight/runtime/short_term_memory.py` modify, existing folder | Optional scoped projection in build_request for future callers. K10–K16 and unchanged H01–H18 |
| 4 · Same approval and owner | `tests/runtime/test_long_term_memory.py` create, existing folder | unittest cases and local fixtures exercising both classes, discovered by Section 15 commands |
| 5 · Coding agent, qualifying failure only | `docs/failure-log.md` create or append, existing folder | AGENTS.md §12 evidence and prevention for future reviews, inspect entry against failure |
| 6 · Coding agent, after evidence review or concrete blocker | `docs/implementation/module-02/task-08/task_completed_summary.md` create in new folder | Compare changes and Dan’s results with A–E for independent review |
| 7 · Coding agent, separate documentation authorization | `docs/implementation/module-02/checklist.md` modify, existing folder | Preserve lock and append verified history for planner comparison with approvals |
| 7 · Same gate and owner | `docs/implementation/module-02/checklist_completion_summary.md` modify, existing folder | Record outcome, limitations and evidence for planner comparison with report |

## 9. Architectural requirements

Use a single scope per instance. The application chooses whether to share the instance and must own authorization for that scope. Exact project and agent matching permits new task and run IDs while excluding cross-agent communication. A shared process-wide index would require additional partitioning and lifecycle management. One instance per run would lose reuse.

Use an immutable tuple with bounded linear comparisons. At 16 entries this avoids an index and mutable views. Reject excess additions so an unrelated write cannot silently discard an approved convention. Explicit withdrawal permits correction without an eviction policy. Keep the import direction from short-term memory to long-term memory to execution context. No reverse dependency. Omitting the argument and discarding the store ends reuse without a migration.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity and architecture.** Keep scope checking and storage local. Reuse the real request builder and permission path. No repository interface or framework.
- **Quality and maintainability.** Type public methods and private state, name limits, document trusted inputs, snapshot semantics and errors. Preserve existing formatting and call conventions.
- **Security.** Validate before mutation or external callbacks. Use fixed diagnostics and synthetic data. Keep approval separate from tool authority.
- **Testing.** Assert exact facts, callback order and state after failures. Use real runtime components and deterministic external callbacks. Preserve earlier assertions.
- **Change management.** Review each changed line and new file. No dependency churn, suppressions or unrelated cleanup. Document approved deviations and renew evidence after edits.

## 11. Required inputs and outputs

Public signatures in `moonlight.runtime.long_term_memory` follow. All execution arguments are exact, normally constructed AgentExecutionContext instances from trusted application code.

- `MAX_KNOWLEDGE_FACTS = 16` and `MAX_KNOWLEDGE_CHARS = 512` are independent of run history limits.
- `LongTermMemory(*, execution: AgentExecutionContext)` binds the exact pair (execution.context.project_id, execution.context.agent_id). Compare strings as given, including case and whitespace.
- `remember(*, execution: AgentExecutionContext, fact: str, approved: bool) -> None` requires explicit trusted True. Append a distinct fact in insertion order. An exact duplicate succeeds unchanged, including at capacity.
- `recall(*, execution: AgentExecutionContext) -> tuple[str, ...]` returns the current ordered facts only. Empty means an empty tuple. Prior snapshots remain stable.
- `forget(*, execution: AgentExecutionContext, fact: str) -> None` removes the exact fact if present. Missing is a successful no-op. Reapproval after removal appends at the end.
- A fact is an exact str of 1–512 Python characters, printable according to [Python 3.11 str.isprintable](https://docs.python.org/3.11/library/stdtypes.html#str.isprintable), nonblank after strip. Preserve the original text. Reject multiline strings and control characters. No parsing or instruction interpretation.
- Append keyword-only `long_term_memory: LongTermMemory | None = None` to ShortTermMemory.build_request. Preserve count_tokens, recent_count and ModelRequest return type. None skips lookup. A supplied store contributes every recalled fact in order, each prefixed exactly `Project knowledge: `, after original facts and before Task 07 completion and observation lines. No cross-source deduplication. Depth zero suppresses only observations. Empty store equals omission. Never cache these lines.
- Example with one base fact and verified design at depth zero gives exactly `["Use staging", "Project knowledge: Sign-in uses email.", "Completed steps: design"]` in task.facts. All other fields follow the destination run.

## 12. Dependencies and integration requirements

Use the existing Python 3.11.18 pin, uv 0.14.0 and locked dev group. Reviewed Pydantic 2.14.4, NumPy 2.4.6 for this Python, Ruff 0.17.8 and basedpyright 1.40.3. No new package, configuration, schema, migration, network service or CI change. Keep the [existing dataclasses.replace behavior](https://docs.python.org/3.11/library/dataclasses.html#dataclasses.replace) on the inner context. The execution wrapper has required initialization-only inputs. Do not clone it. Task 08 supplies an opt-in runtime API. Automatic loop wiring remains deferred.

## 13. Error handling requirements

Apply checks in this order. Use fixed messages without supplied values. Failed operations leave store, bound facts, records and progress unchanged.

1. Constructor and store methods reject wrong execution types including subclasses with TypeError. For methods, mismatched scope raises PermissionError before approval, fact validation or membership checks. No callback on store operations.
2. For remember, reject a non-exact bool with TypeError and False with PermissionError even for duplicates. Missing required arguments use normal Python TypeError.
3. For remember and forget, reject wrong fact types including subclasses with TypeError, then invalid length, blank or nonprintable text with ValueError. On remember check duplication before raising OverflowError for a distinct seventeenth fact. No partial writes.
4. For request builds retain existing recent_count type and range checks then counter callability. Reject a non-None store of any other exact type with TypeError. Recall once before reading grants. Propagate scope denial before either callback. No fallback to an empty store.
5. Preserve grant and count errors, cancellation and original callback exceptions. Count the complete request once. Exact fit succeeds. One over raises the existing ValueError. Never silently drop knowledge, retry or dispatch. A caller can explicitly build again without the store.

## 14. Security requirements

Only the trusted application may construct scopes, assert independent approval for reuse across the entire project and agent, select stores or withdraw facts. The required boolean records the caller’s decision at write time. It cannot authenticate the caller. Never derive approval from model text, a tool success, completion, a user-supplied field or a permission string. Do not expose methods to model tools.

The caller must exclude secrets, private results and assignment-only data before admission. Printability cannot establish sensitivity or truth. Treat even approved content as untrusted task data. Never change role, system prompt, grants, readiness or completion based on text. Do not log facts, scopes or callbacks or expose them through store repr or errors. Withdrawal affects future reads only. No guarantee against malicious in-process code or previously copied data.

## 15. Testing instructions

Coding agent writes exactly 16 discoverable unittest methods with K01–K16 in their names. Use subTest for variants. Dan alone runs checks. Use fresh real executions A and B with distinct run and task IDs, same project p1 and planning.planner, and independent recording grant readers. Use p2 and quality.reviewer as negative controls. Use the real plan parser, ShortTermMemory and request builder. Unless specified, use matching scope, approved True and an empty store. For every rejection compare snapshots through a valid caller and check no unexpected callbacks or disclosure.

| ID · criterion | Setup and action | Required observation |
|---|---|---|
| K01 · A | Construct from A, recall from A and B, try non-context, inner context and subclass at construction and each method | Empty tuples initially, TypeError for invalid types, no grant reads |
| K02 · A,B | Add two distinct conventions from A, recall from B, add a third from B, reread A and retain the old snapshot | Exact insertion order, tuple immutability, stable prior snapshot and None write returns |
| K03 · A | Try recall, remember and forget from p2, P1 and p1 with trailing space. Combine mismatch with invalid fact and False | PermissionError first, no data or mutation. Independent p2 store retains its own value |
| K04 · A | Repeat all three operations as reviewer in p1. Interleave separate reviewer and fresh planner stores | Denied across agents. New stores empty. Same-scope instances share nothing implicitly |
| K05 · B,D | Omit approval, pass 1, None and false-like text, then False with invalid, new and existing facts | TypeError for missing or wrong types, PermissionError for False, no promotion or removal |
| K06 · B | On both writes try None, bytes, str subclass, empty, spaces, newline, tab, NUL, lone surrogate and 513 characters | Section 13 type or value errors. Preserve existing contents |
| K07 · B | Add one printable Unicode character, 512 printable characters, case and space variants and exact repeats | Preserve exact values and order, duplicates occupy one slot, literal limits match |
| K08 · B | Fill 16, repeat first, try 17th, withdraw middle, add 17th | Duplicate succeeds, overflow preserves all 16, later insertion succeeds at end |
| K09 · A,B | Withdraw first fact from B twice, inspect previous snapshot and reapprove from A | None both times, remaining order stable, prior tuple unchanged, reapproved fact last |
| K10 · C | Build B requests with omitted, None and empty store. Combine invalid depth, noncallable counter and invalid store including subclass | Identical valid requests. Depth then counter then store errors before callbacks |
| K11 · A,C,D | Record a successful design attempt with private result in A. Recall before explicit approval of a separate convention. Build a fresh B request with store and distinct base fact | No automatic promotion. Only B’s fact and prefixed convention, no A progress, IDs, private data or history. B remains ready |
| K12 · C | Give B verified design and a later incomplete ready attempt. Include two approved facts. Build at depth one and zero, mutate returned facts and rebuild | Exact original facts, both prefixed lines, completion then selected observation only at one. Fresh output, unchanged context and memory |
| K13 · A,C,D | Build against wrong project and wrong agent stores, then correct store. Withdraw from A and rebuild B | PermissionError before callbacks on mismatch. Next valid builds reflect withdrawal. Earlier request stays intact |
| K14 · C,D | Add text claiming completion and tool grants. Build with tasks:create then revoke and rebuild. Inspect store repr and errors with synthetic sentinel | Only task facts contain added text. Unchanged system, role and progress. Only first request offers create_task. No sentinel in repr or errors |
| K15 · C | Window 100, reserve 20. Inspect complete counter input including knowledge and return 80 then 81 at zero depth. Explicitly omit store and return 79 | Exact fit passes, overflow fails once, explicit rebuild succeeds. One grant read then one count per build, no trimming or mutation |
| K16 · C,D,E | With approved content, raise in reader, supply malformed grants, then raise in counter including cancellation. Restore callbacks and rebuild | Reader failures prevent count. Original callback exception identities propagate, no retries. Final build succeeds with same facts |

Inspect private retention, imports, absence of logging and unchanged dispatch and CLI separately. Use deterministic fixtures for external callbacks only. No concurrent writer, provider accuracy, database, timing or live security tests apply to this single-writer in-process boundary.

**Dan’s verification** from the Section 8 root in Bash with uv 0.14.0 and access to managed Python and locked packages. Run the full check first to sync the environment. Capture each exit immediately.

```bash
git rev-parse HEAD
git status --short
git hash-object src/moonlight/runtime/long_term_memory.py src/moonlight/runtime/short_term_memory.py tests/runtime/test_long_term_memory.py
./scripts/check.sh
echo $?
uv run --no-sync python -m unittest -v tests.runtime.test_long_term_memory
echo $?
```

Expect setup and all four phases passing, zero type warnings, 246 discovered and run including all 230 prior IDs and 16 focused passes. Both check exits must be 0. Require zero failures, errors, skips, expected failures, unexpected successes and discovery errors. Reconcile changed baselines by ID. Request actual commands, exits, counts, warnings, phase output, sanitized failures, tested revision, working-tree differences and three blob IDs in command order. Match applicable Dan-triggered CI to checkout SHA, including PR merge revisions, run link, candidate files and regression IDs. Agents never trigger CI. Distinguish setup, test and product failures. After authorized corrections or formatting, identify stale evidence and give Dan rerun commands.

## 16. Expected results and gains

A later assignment can reuse a reviewed convention without replaying an earlier tool call. The runtime checks scope before exposing facts and counts them under the destination request budget. This supplies an input for later bounded execution. Independent approval sourcing, cumulative budgets, loop execution, failure handling and the integrated module demonstration remain outstanding.

## 17. Acceptance criteria

| ID | Pass condition | Evidence |
|---|---|---|
| A | Exact project and agent isolation on every operation, explicit cross-run reuse and independent instances | K01–K04, K09, K11, K13 and retention inspection |
| B | Explicit approval, bounded validated facts, deterministic duplicate and withdrawal behavior, atomic failures | K02, K05–K09 and source review |
| C | Optional fresh projection preserves history semantics, caller facts, callback order, grants, token limits and error behavior | K10–K16 and unchanged H01–H18 |
| D | No automatic promotion, private history leakage or authority changes. Denials precede disclosure | K03–K05, K11, K13–K14, K16 and Section 14 inspection |
| E | Only authorized files and behavior, approvals and matching focused, regression and applicable CI evidence | K16, Sections 8 and 15, diff, file identities and Dan’s evidence |

## 18. Completion checklist

- [ ] Dan approves this exact contract. Coding agent creates only `docs/implementation/module-02/task-08/task_summary.md` and stops. Planner reviews. Dan separately approves implementation against the latest summary.
- [ ] Recheck the checkout, implement only the three Python paths in Section 8, inspect all changes and capture file identities. Stop for approval on material deviations.
- [ ] Give Dan the Section 15 handoff, say **Awaiting Dan’s test results** and stop.
- [ ] Compare Dan’s results with the candidate and A–E. At reporting or blocker time apply AGENTS.md §12 only to qualifying failures. Append once per cause with date, task ID, failure, confirmed or suspected cause, fix or open status and prevention. Preserve history.
- [ ] After review or for a concrete blocker create `docs/implementation/module-02/task-08/task_completed_summary.md`. Include implementation summary, all file actions, criterion-level verification separating inspection and Dan’s evidence, commands, revision, edge cases, security, regressions, approved deviations, remaining issues and one final status. Use None where applicable.
- [ ] Use COMPLETED for all mandatory evidence satisfied, COMPLETED WITH KNOWN ISSUES for verified mandatory criteria with nonblocking issues, BLOCKED for missing prerequisites or evidence, FAILED for confirmed required failure. Missing or skipped required checks preclude completion. Stop after the report.
- [ ] Wait for independent planner review, Dan’s explicit acceptance and separate documentation authorization. Only then may the coding agent update both `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md`.
- [ ] For missing prior outcomes inspect each relevant Section 18, completion report and approval evidence. Clarify gaps with Dan before recording affected outcomes. Preserve lock and history. Record verified results, limitations and approvals. Stop after both updates. No subsequent task is authorized.

## 19. Known constraints and assumptions

Dan’s decision covers the proposed project-and-agent scope, explicit trusted approval flag, withdrawal, 16 facts of 512 printable characters each and all-or-none opt-in projection. The locked sequence leaves these choices open. A full snapshot can exceed the window even at zero history depth. The application owns scope provenance, appropriate reuse across assignments, store lifetime and sequential access. Process exit loses data. If finer access controls, simultaneous writers, selective retrieval or durable recovery become necessary, pause and present the smallest scope change for approval.
