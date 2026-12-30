# Moonlight · Module 02 · Task 07 — Short-Term Memory

**PROPOSED · Contract revision 1 · 30 December 2026**  
Dan’s contract approval permits the understanding stage only. Separate implementation approval is required.

## 1. Task overview

Agent Fundamentals, Task 07 of 12, locked checklist revision 1. Dependencies are Module 02 Tasks 03–06 and Module 01 request limits and public tool outcomes. Tasks 01–06 are accepted. The later module records resolve the pending review note in Task 06’s report. Task 03 and 04 contracts confirm Task 02 acceptance.

Inspected local main at `1bb87daf5db51f04dbe413720fbe08025840de4b`. The only local changes were unstaged edits to `.codex/agents/moonlight-coder.toml` and `.codex/agents/moonlight-planner.toml`. Protect both. No nested rules, failure log, Task 07 directory or existing run memory found. Task 06 source and test blobs match its report. Dan reported 212 passing tests. Inspection found 212 test methods. Fresh verification is required for Task 07.

## 2. Objective and purpose

A worker can validate a plan, check prerequisites and perform a single turn. Today the caller must carry progress between decisions. Give the future loop a run-scoped record of recent tool attempts and public observations, plus a reliable view of verified progress. A later request can use these facts even after earlier attempts leave memory.

## 3. Scope of implementation

Add one synchronous in-memory runtime component and its unittest module. Bind one execution context and one validated plan per instance. Record a bounded sequence of tool attempts, preserve completed IDs separately, expose current dependency groups, and build a budgeted request. Exercise real boundaries in tests. Existing production entry points and their callers retain their behavior.

## 4. What to do

- Start empty. Show which steps are ready using the existing evaluator.
- Retain the newest 16 attempts in chronological order, including repeated failures. Keep each action and observation together.
- Accept completion only on a successful attempt with a separate, explicit, trusted completion assertion. Preserve completed IDs through eviction.
- Project safe summaries into task facts with current effective permissions, original context limits and a caller-selected history depth. Reject overflow without changing memory.
- Demonstrate two isolated runs and an authentication plan where review needs two completed branches.

## 5. How to do it

1. **Understand.** Read AGENTS.md, this entire contract and Sections 7–8 sources. Inspect status, staged and unstaged diffs and untracked paths read-only, excluding the reserved planner file per AGENTS.md. Report task, stage and authority before writing. If applicable instructions conflict or the baseline materially differs, stop for Dan.
2. Write only the eleven-item understanding report in Section 8. Cover objective, observable behavior, sequence, exact existing and new paths with reasons, practices, exclusions, tests and commands, acceptance outcomes, risks and deviations. Use “None” where applicable. End with **Awaiting Dan’s approval to implement this task.** End the turn. Revisions require another stop.
3. **After explicit implementation approval for the latest report**, recheck the checkout. Define the capacity and immutable record, then the bound memory and initial dependency evaluation. Use private instance state and read-only views. No constructor for seeding arbitrary progress.
4. Implement recording in Section 13 order. Use the stored evaluation to check readiness. Obtain the public observation through the existing serializer. On verified completion pass prior completed IDs plus the new ID to the evaluator. Use its plan-ordered result. Prepare the new tuple and evaluation before publishing either. Preserve prior snapshots.
5. Implement request projection. Select the newest requested records, oldest selected first. Handle zero explicitly. Append the derived facts to a fresh inner AgentContext using dataclasses.replace. Read bound grants once and delegate to build_model_request exactly once with the original limits and counter. No permission caching.
6. Write Section 15 tests. Inspect every tracked and untracked change, compare with this contract and capture candidate file identities. Hand verification to Dan and stop. Follow Section 18 for reporting and documentation.

## 6. What NOT to do

Do not start iteration, choose a step, execute handlers in memory, infer progress from model text or successful dispatch, or retry a tool. No transcript, reasoning trace, raw arguments, handler data, plan instructions in derived facts, cross-run retrieval, storage backend, cumulative budgets, termination policy, CLI changes or new dependencies. Do not alter the legacy request schema, prompts, permission checks, tool turn, evaluator or CI. Avoid matching exception strings, counting partial requests, silently trimming original facts or estimating tokens by character count.

## 7. Existing files and components to inspect

All paths are repository-relative and read-only except the expressly gated records in Section 8. Expand each brace list into its named files.

| Paths | Purpose |
|---|---|
| `AGENTS.md`, applicable nested rules, `docs/failure-log.md` if present | Authority, scope, previous failures and evidence |
| `docs/implementation/module-02/{checklist.md,checklist_completion_summary.md,task-07/task.md}` | Lock, decisions and exact assignment |
| `docs/implementation/module-02/task-{03,04,05,06}/{task.md,task_summary.md,task_completed_summary.md}` | Binding, proposal boundary, validated plans, trusted snapshots, prior limitations and evidence. Early flat paths are historical |
| `docs/implementation/module-01/task-{08,09}/task.md` | Complete request counting and single-turn compatibility |
| `src/moonlight/runtime/{execution_context,dependency_evaluation,tool_turn}.py` | AgentExecutionContext.context, get_grants, evaluate_dependencies, DependencyEvaluation and legacy run_tool_turn |
| `src/moonlight/protocol/{model_request,execution_plan,agent_decision}.py` | AgentContext, ModelRequest, build_model_request, ExecutionPlan, MAX_STEP_ID_CHARS, parse_execution_plan and parse_agent_decision |
| `src/moonlight/agents/{agent_registry,agent_permissions}.py`, `src/moonlight/tools/{tool_registry,tool_dispatcher,schemas}.py` | Registered identities, current grants, create_task, ToolCallResult, dispatch_tool_result and serialize_tool_result |
| `tests/runtime/{test_execution_context,test_dependency_evaluation}.py`, `tests/integration/test_tool_turn.py`, `tests/protocol/{test_model_request,test_execution_plan,test_agent_decision}.py`, `tests/tools/test_tool_dispatcher.py` | Isolation, integration, boundary assertions and regressions |
| `.python-version`, `pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml`, `scripts/{check.sh,run_tests.py}` | Pins, discovery, required checks and revision evidence |

## 8. Files expected to be created or modified

Repository root is `/home/danish/projects/Multi-Agent-System/moonlight`. Dan creates **NEW FOLDER** `docs/implementation/module-02/task-07/` under the existing module directory when placing this contract. All other folders already exist. No deletions, moves, package initializers or existing source/test modifications.

| Order and owner | Exact path and action | Contents, dependencies, consumer and verification |
|---|---|---|
| 0 · Planner supplies, Dan places | `docs/implementation/module-02/task-07/task.md` · new folder, new file | This contract derives from the lock. Dan reviews it before coding agent understanding |
| 1 · Coding agent after contract approval | `docs/implementation/module-02/task-07/task_summary.md` · reuse placed folder, create | Section 5 understanding based on checkout and contract. Planner compares, Dan decides |
| 2 · Coding agent after implementation approval | `src/moonlight/runtime/short_term_memory.py` · existing folder, create | MemoryRecord, ShortTermMemory, record_tool and build_request use Section 7 boundaries. Future loop consumer. Verified by H01–H18 |
| 3 · Same approval | `tests/runtime/test_short_term_memory.py` · existing folder, create | ShortTermMemoryTests and local fixtures exercise runtime and integration. Dan verifies via discovery and checks |
| 4 · Coding agent at report or blocker only | `docs/failure-log.md` · existing docs folder, conditional create or append | Only qualifying AGENTS.md §12 causes. Review against failure evidence, preserve earlier entries |
| 5 · Coding agent after evidence review or concrete blocker | `docs/implementation/module-02/task-07/task_completed_summary.md` · reuse task folder, create | Diff, results and Section 17 mappings for independent review and Dan’s decision |
| 6 · Coding agent after Section 18 gates | `docs/implementation/module-02/checklist.md` · existing folder, gated update | Append verified outcome and decisions from reviewed report and Dan’s approvals. Planner checks locked order |
| 7 · Same documentation authorization | `docs/implementation/module-02/checklist_completion_summary.md` · existing folder, gated update | Record scope, evidence, limitations and approval history. Planner compares both records with decisions |

## 9. Architectural requirements

The proposed policy is one single-writer object per trusted execution and plan. Store references to those inputs once. Retained history is a tuple of at most 16 small immutable records. A tuple copy costs at most 16 references and makes earlier snapshots stable. Sixteen is a proposed retention policy, independent of token capacity. Completed IDs come from the separate evaluation bounded by the 128-step plan. Eviction cannot reopen a step.

Runtime depends on protocol and tools through existing interfaces. A fixed action category and public observation keep the projection bounded even when a handler returns large private data. This sacrifices tool-specific detail. The future loop retains responsibility for associating each actual attempt with its step and verifying completion. Task 09 must account for cumulative usage independently of this lossy history.

Use explicit recent_count to trade detail for space. One full count per build keeps callback behavior predictable. A caller may request fewer observations after overflow. Mandatory progress and base data always remain. Replacing the inner context preserves validation and avoids reconstructing the outer binding with its init-only fields. [Python 3.11 dataclasses.replace](https://docs.python.org/3.11/library/dataclasses.html#dataclasses.replace)

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Use a small typed instance, tuples and local candidate values. Avoid stores, generic event systems and speculative hooks.
- **Architecture.** Reuse validation, grants, serialization and counting at their existing boundaries. Keep imports one-way.
- **Quality.** Name the capacity, annotate public interfaces, document caller obligations and make error precedence explicit.
- **Maintainability.** Preserve CLI, legacy callers, package layout and existing public errors. Keep fixtures local to the test module.
- **Security.** Limit stored fields and derived facts. Keep authority with application code. Prevent sensitive diagnostics.
- **Testing.** Assert complete outputs, order, absence of calls and post-failure state. Use real Moonlight components with deterministic external callbacks.
- **Change management.** Protect local edits, review new files and diffs, and stop for Dan before changing scope, interfaces, dependencies or architecture.

## 11. Required inputs and outputs

These are interface specifications. All listed method arguments are keyword-only.

| Interface | Contract |
|---|---|
| `MAX_MEMORY_RECORDS` | Integer constant 16 |
| `MemoryRecord` | Frozen keyword-only dataclass with repr disabled. Fields in order are `step_id: str`, `action: Literal["tool"]`, `observation: str`, `completed: bool`. Produced internally. No API accepts a caller-built record |
| `ShortTermMemory(*, execution: AgentExecutionContext, plan: ExecutionPlan)` | Exact validated instances. Initialize with evaluate_dependencies on empty completed IDs. Bind once. No callbacks |
| `records: tuple[MemoryRecord, ...]` | Read-only property, initially empty, oldest retained first |
| `progress: DependencyEvaluation` | Read-only property, current frozen Task 06 partition in plan order |
| `record_tool(*, step_id: str, outcome: ToolCallResult, completed: bool) -> None` | Caller supplies an actual attempt’s trusted envelope and independent completion determination. Require a currently ready step. Append one record with action `tool` and exact serialize_tool_result output. Only verified success advances progress |
| `build_request(*, count_tokens: Callable[[ModelRequest], int], recent_count: int = MAX_MEMORY_RECORDS) -> ModelRequest` | Return the actual freshly counted request. Use up to the requested number available. Keep stored history intact |

Exact projection after the original facts, each line a separate fact, no extra whitespace or trailing newline:

- If completed IDs exist, append `Completed steps: design,api` using comma-joined plan-order IDs. Omit this line for zero completions.
- For each selected record append `Step design | action=tool | observation={"ok":true} | completed=true`. Substitute the validated step ID, exact public JSON and lowercase boolean. A failure example is `Step api | action=tool | observation={"ok":false,"error":{"code":"TOOL_FAILED","message":"Tool execution failed."}} | completed=false`.
- With no progress and no selected records, facts equal the original facts. Keep system, role, objective, assignment and all original facts verbatim. Tools follow the current grants. Add no request keys. Never parse these lines back into state.

## 12. Dependencies and integration requirements

Use the existing Python >=3.11 project and standard library. Reviewed pins are managed CPython 3.11.18, uv 0.14.0, uv_build 0.12.5, Pydantic 2.14.4, pydantic-core 2.50.5, NumPy 2.4.6 for Python 3.11, Ruff 0.17.8 and basedpyright 1.40.3. No new setup, package, lock, configuration, database, migration, external service or CI work. Current discovery covers both new Python paths. Task 10 owns production iteration. Dan controls rollback of the two additions together, preserving review history.

## 13. Error handling requirements

Apply native Python argument binding first. Reject missing, positional or unknown parameters with TypeError. For explicit checks use the following order and fixed messages.

1. Constructor checks exact execution then plan types. Raise TypeError with `Expected AgentExecutionContext` or `Expected ExecutionPlan`.
2. Recording checks exact str step ID then exact bool completed. Raise TypeError with `Expected step ID` or `Expected completion flag`. Check length 1 through MAX_STEP_ID_CHARS before membership. Out-of-range, unknown, blocked or already completed IDs raise ValueError with `Step is not ready`.
3. Call serialize_tool_result once. Preserve its ValueError with `Invalid tool result`. Reject a valid failure with completed true using ValueError with `Failed attempt cannot complete step`. Allow successful incomplete attempts. Propagate evaluator errors. Every rejection leaves both views intact.
4. Building checks exact int recent_count, inclusive 0–16, then callable counter before any grant read. Use TypeError for wrong types and ValueError for range, with `Invalid recent count` or `Invalid token counter`. Propagate grant errors before counting. Preserve builder count validation, equality acceptance and ValueError with `Context window exceeded` on overflow.
5. Propagate callback exceptions and cancellation unchanged, including errors resembling overflow. No automatic retries, fallback, partial requests or memory mutation on build. Repeating a valid incomplete attempt deliberately records it again. The caller owns deduplication and replay prevention. A later valid call works independently.

## 14. Security requirements

Trusted code selects the run, scope, validated plan and safe-to-disclose step IDs. It verifies provenance, authorizes dispatch independently, and supplies genuine outcomes and evidence. Memory cannot authenticate an arbitrary caller or prove an effect occurred. A model decision, plan instruction, task fact or serialized summary grants no authority. Never accept alternate run IDs, grants or completion lists on operations.

Use only validated IDs, a fixed action, canonical public JSON and a boolean in records. Never retain the submitted envelope, model proposal, raw tool name or arguments, handler result, exception detail or grants as history. Keep bindings and history out of repr, logs and local validation errors. Existing original facts remain caller-scoped. A trusted counter must treat the request as read-only. No protection against hostile in-process code, deliberate secrets in approved input fields or caller callback diagnostics is claimed.

## 15. Testing instructions

Coding agent writes exactly 18 discoverable unittest methods H01–H18, using subtests for variants. Dan runs all checks. Use unittest.IsolatedAsyncioTestCase for the async integration path. Keep test names prefixed test_h01_ through test_h18_. Never mock the component, evaluator, parser, serializer, request builder or authorization.

Default fixture uses a real AgentExecutionContext for run r1, project p1, task t1, planning.planner, objective “Plan authentication”, assignment “Check prerequisites”, facts (“Keep this fact”,), window 100 and reserve 20. A recording reader returns the tasks:create grant. A recording counter returns 50 unless varied. Parse a real plan in order design, api, ui, review with nonblank instructions. Both api and ui depend on design. Review depends on both. Use a fresh memory per scenario. Success is a real-shaped ok true result with a private sentinel dictionary. Use tool_failure for canonical failures. Unless specified, constructions and recordings cause zero callback calls. Builds cause one scoped read then one count and preserve both memory views. Every rejected record leaves both prior views unchanged.

| ID · criterion | Setup and steps | Expected output and effects |
|---|---|---|
| H01 · A | Construct default memory and inspect both views | Empty tuple, only design ready, api/ui/review blocked in order, none completed. No reads |
| H02 · A,E | Supply wrong bindings singly and together, omit required inputs, try positional arguments, seed progress or override run | Section 13 types and precedence. No callbacks or usable partial instance |
| H03 · A,B | Record design success twice with completed false, inspect records and return values | Both return None, two identical chronological tool records, exact public success and false, design still ready |
| H04 · B | Complete design, ui, api, review in that order using successful verified attempts. Inspect after each | Branches unlock together. Review blocked until both finish. Final completion order design/api/ui/review, history follows actual order, no remaining work |
| H05 · B,D | For each of TOOL_UNAVAILABLE, INVALID_ARGUMENTS and TOOL_FAILED, record false then attempt true | Exact independent canonical JSON and false stored once per valid attempt. Invalid completion raises specified error, design stays ready |
| H06 · B,D | Submit None, extra keys, non-dict success result, invalid ok type, forged failure message with private text and true completion. Then valid success | Serializer error precedes failure-completion check. No private text in local exception. Valid call recovers |
| H07 · B | Try empty, oversized, unknown, case-changed and blocked IDs with malformed outcome. Complete design and try it again | Readiness error before serialization in each case. No repeated completion |
| H08 · A,B | Try ID subclass, non-string with bad flag, integer flag, missing outcome, extra grants and positional record calls | First invalid type or native error per Section 13. No coercion, callbacks or state changes |
| H09 · A,B | Complete design then check after cumulative totals of 15, 16 and 17 incomplete attempts alternating api and ui. Check at each boundary | Length 16 at each checkpoint. At first overflow only design leaves history. Thereafter retain exact last 16. Design stays completed and review blocked |
| H10 · A,D | Save snapshots, mutate original outcome after recording, try field and property assignment, record again, inspect repr | Frozen fields and read-only properties reject assignment. Earlier tuples and progress stay stable. No private payload or scope in repr |
| H11 · A,D | Interleave two memories with overlapping IDs. Vary run alone, then project, task and agent separately across fresh fixtures. Complete design in one only and build both. Use distinct original fact sentinels | Distinct facts, progress and histories. Correct four-key reads per execution. Reviewer sees no tools |
| H12 · C | Build empty, then after design completion and api failure. Compare whole requests against independent expected dictionaries and real registry schema. Mutate returned facts and nested schema, rebuild | Original facts first, exact summary and chronological lines, registered prompt and role, no extra keys. Counted object returned. Later builds and original context unaffected |
| H13 · C | With three records including verified design, request depths 0, 1, 2 and 16. Try -1, 17, bool, int subclass, noninteger and bad counter together | Correct suffix and mandatory completion line even at zero. No eviction. Invalid depth wins before counter and callbacks |
| H14 · C | Count full populated candidate at 80 then 81. Explicitly rebuild at smaller depth with count 79. Also overflow at zero depth | Equality passes, one over raises, smaller request succeeds, mandatory data still protected. One count per call and no implicit retry |
| H15 · C,D | Build with grant, revoke it and rebuild with same history. Include apparent grant instructions in base facts and plan instructions | Fresh read each time. Only first request offers create_task. Original fact remains data, plan instructions absent, no hidden IDs, callbacks or grants added |
| H16 · C,D | Try noncallable counter, reader exception or malformed grants, counts True, 0 and -1, counter raising its own overflow-like ValueError and cancellation. Restore callbacks | Noncallable rejected before read. Reader failures prevent count. Existing count errors and original callback exception identities preserved, no retry, next valid build succeeds |
| H17 · B,C,D | Parse a tagged create_task decision with valid synthetic title, description, engineering department and normal priority. Check offer and use dispatch_tool_result with fresh grants and recording async handler returning private data. Record success with false, rebuild. Revoke grants and separately dispatch denial, record false and rebuild | Handler called once total with validated args. Public success then TOOL_UNAVAILABLE only, no raw arguments, result or instructions in derived facts. No inferred completion or second handler call |
| H18 · A,B,C,E | Parse 128 independent steps using compact IDs s0 through s127 and short instructions. Complete in reverse order. Build at depth zero with a sufficiently large bound window and deterministic full-request counter | All 128 completed in plan order, final 16 attempts retained in execution order, one complete progress fact and no attempt lines. No truncation or repeated execution |

Compare literal outputs and callback order independently of the logic under test. Inspect bounded retention and absence of hidden references, logging, production wiring and unapproved changes. Interleaving covers independent instances. Concurrent writes to one instance, provider token accuracy, databases and timing benchmarks are outside this synchronous in-memory boundary.

**Dan’s verification.** From the repository root in Bash with uv 0.14.0 and access to managed Python and locked packages, run the required full check first. Capture each exit immediately. The focused command uses the synchronized environment.

```bash
./scripts/check.sh
echo $?
uv run --no-sync python -m unittest -v tests.runtime.test_short_term_memory
echo $?
```

Expect all four phases passing, zero type warnings, 230 discovered and run including all 212 baseline IDs, and 18 focused passes. Both exits must be 0 with zero failures, errors, skips, expected failures, unexpected successes or discovery errors. If the baseline changed, reconcile IDs before relying on the count.

Request actual commands, outputs, exits, phase results, counts, warnings, sanitized diagnostics, tested revision, working-tree differences and both Python blob IDs. Match applicable Dan-triggered hosted checks to their tested checkout SHA and candidate files, including PR merge revisions. Record run links and regression ID comparison. Agents never launch checks or CI. Formatting after results invalidates evidence. Distinguish environment, test and product failures, identify stale results and give Dan rerun commands after approved corrections.

## 16. Expected results and gains

A caller can record a denied attempt, see the step remain ready, later supply verified success and build a request showing progress under refreshed permissions. After eviction it can still determine whether review may start. This connects planning and observations to the next request. The caller still manages dispatch, completion evidence and execution sequencing. The integrated module demonstration remains pending.

## 17. Acceptance criteria

| ID | Pass condition | Evidence |
|---|---|---|
| A | Each instance binds once, exposes immutable snapshots and retains at most 16 whole attempts independently | H01–H03, H08–H11, H18 and state inspection |
| B | Trusted ready-step recordings are atomic. Failures and incomplete successes never advance progress. Completed IDs survive eviction in plan order | H03–H09, H17–H18 |
| C | Exact fresh requests honor selected depth, base facts, current grants, complete count and reserve. Overflow and callback failures preserve state | H12–H18 |
| D | Only public data enters history and derived facts. Attempts confer no authority. Real integration and isolation preserve private boundaries | H05–H06, H10–H12, H15–H17 and inspection |
| E | Approved scope and gates, file identities, full regression IDs, focused results and applicable CI evidence agree | H02, H18, Sections 8 and 15, reviewed diff and Dan’s evidence |

## 18. Completion checklist

- [ ] Dan approves this exact contract. Coding agent writes only `docs/implementation/module-02/task-07/task_summary.md` and stops. Planner reviews. Dan separately approves implementation against the latest summary.
- [ ] Recheck checkout and implement only Section 8 Python additions. Inspect all changes and record file identities. Stop for renewed approval on material deviations.
- [ ] Give Dan Section 15 handoff and say **Awaiting Dan’s test results**. Stop for evidence.
- [ ] Review Dan’s evidence against the candidate and A–E. At report or blocker time apply AGENTS.md §12 only to qualifying failures. Record date, task ID, failure, confirmed or suspected cause, fix or open status and prevention once per cause. Preserve prior entries. Omit the log when nothing qualifies.
- [ ] Create `docs/implementation/module-02/task-07/task_completed_summary.md` after review or for a concrete blocker. Include implementation summary, file actions, criterion-level verification separating inspection and Dan’s results, revision, commands, edge cases, security, regression evidence, approved deviations, remaining issues and one final status. Use None where appropriate.
- [ ] Use COMPLETED only with all required evidence, COMPLETED WITH KNOWN ISSUES only for verified mandatory criteria with nonblocking issues, BLOCKED for missing required evidence or prerequisites, FAILED for confirmed required failure. Missing or skipped checks rule out either completion status. Stop immediately after the report.
- [ ] Wait for independent planner review, Dan’s explicit acceptance and separate documentation authorization. Only then may the coding agent update both `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md`.
- [ ] For any missing earlier outcome inspect that task’s Section 18, completion report and approval evidence. Ask Dan about gaps before recording affected outcomes. Preserve prior decisions, historical paths and lock. Record verified results, limitations and actual approvals. Stop after both updates. No next task authorization follows.

## 19. Known constraints and assumptions

Dan’s contract decision covers the proposed 16-record cap, tool-attempt granularity, explicit completion assertion and selectable request depth. The locked checklist specifies bounded history and context isolation without prescribing those choices. A progress-only request may still exceed the window. The caller must handle that failure. This memory has no durable recovery, independent proof of completion, historical audit guarantee or support for concurrent writers. If another action category, independent non-tool completion, automatic compaction or a different request shape becomes essential, pause and present the smallest scope adjustment to Dan.
