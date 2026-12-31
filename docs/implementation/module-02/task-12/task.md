# Module 02 · Task 12 · End-to-End Agent Integration

## 1. Task overview

**PROPOSED · Contract revision 1 · Awaiting Dan’s approval.** Final item of [locked checklist revision 1](../checklist.md), 12 tasks. Prepared 31 December 2026 against clean local `main` at `a99d7208c7d5bdb33de770c68c29562dadf1302e`. Only Task 12 is assigned.

The [progress record](../checklist_completion_summary.md) and checklist history record acceptance of Tasks 01–11. Dan reported the Task 10 checkpoint passing again with Task 11 and 293 passing tests. The four Task 11 Python blob IDs and the unchanged Task 10 integration test blob match this checkout. These are historical execution results and current file inspection. The planner ran no checks.

This proposal specifies the remaining [approved capability target](../capability_target.md). Contract approval permits only the understanding report. Dan separately approves implementation, runs tests and decides acceptance.

## 2. Objective and purpose

Give Dan one offline command to inspect what a single worker actually created for “Plan a user authentication feature” and why each interrupted run stopped. Dan can compare the reported progress with writes, calls and charges before accepting the module.

Consume Module 01’s request builder, registry, schema, dispatcher and public serializer through the accepted Module 02 identity, permissions, execution context, decisions, plan, dependency evaluation, memory, budget, loop and terminal outcomes. The integration test and CI consume the same demonstration as Dan. Later workflows can rely on the verified runtime boundary. The exercise teaches why an admitted call, a write and a verified step need separate evidence.

## 3. Scope of implementation

Extend the existing example and its integration tests only. Preserve the two-step checkpoint, its exact JSON and L10-11. Add the four-step success and all stop scenarios in section 15. Retain the original single-turn integration cases. Documentation follows the separate gates in sections 8 and 18.

## 4. What to do

Support `uv run --no-sync python examples/module_02_agent.py demonstrate` from the repository root. Run each scenario independently and sequentially. Print a compact JSON report with one row per scenario. Exit zero only when all expected successes and stops match observed evidence. Dan must be able to distinguish a rejected action from a handler that ran without completing its step.

The successful run must verify four distinct planning records in order `design, api, ui, review`, six model entries, four handler entries and ten admissions. Show that an approved fact reaches counted requests in scope, that another project cannot recall it, and that subsequent decisions receive only public observations and verified progress.

## 5. How to do it

1. Inspect sections 7–8 and protect existing changes. Retain `matches_fresh_write`, including its import from the L10 tests. Define the fixed plan, expected task values, scenario inputs and expected outcomes separately from observed data.
2. For each case create a fresh `AgentExecutionContext`, unique run ID, exact scope permission reader, limits, counters, records and callbacks. Seed a real `LongTermMemory` via `remember(..., approved=True)` under a separate source run with the same project and planner as success. Use that store for success and the other-project probe. Never inject the stored fact into base facts or scripted replies.
3. Call `run_agent_loop` once per row. Its planning request must obtain the plan as JSON from the deterministic responder. For actions, inspect the selected step, instruction, visible names, prior completion facts and canonical observations before replying. Verify final phase after four effects. Compare the counted request with what the responder actually received before any deliberate mutation. Track discrepancies outside callbacks so an expected failure cannot conceal a failed fixture check.
4. Count every responder and handler entry before any deliberate failure or suspension. Capture the current write position before each proposed tool call. Have the real handler append the validated `CreateTaskArgs` it receives, except in the explicit fault cases. Return a synthetic private receipt on success. Verify the bound execution, selected step, tool name and exactly one fresh matching record at that position using `matches_fresh_write`. Record verifier entries independently. An acknowledgment alone never verifies a step.
5. Check the actual sequence of counted requests, entries, writes, verifications and terminal evidence. In particular, exercise the join with `review` declared before `ui` in the missing-effect case. A merely linear implementation would attempt review too soon. Keep the success plan in the target order.
6. Use the Task 11 event-driven cancellation pattern in section 13. Compare the returned or captured result and observations against sections 11 and 15. Validate the complete report before printing. Write the independent integration assertions, inspect the diff and hand off to Dan.

## 6. What NOT to do

Do not implement a second loop, readiness algorithm, dispatcher, budget or permission system. Do not call `run_tool_turn` for an already obtained tagged decision. Do not preload a parsed plan, simulate writes with expected records, replace runtime dependencies with mocks, derive observations from expected counts, or rely on Python `assert` for command success.

Exclude changes to product code, the installed CLI, checkpoint behavior, prior tests or reports, capability diagram, dependency files, CI and rulebooks. No live provider, persistence, automatic recovery, authentication implementation, multi-agent work, deployment or Module 03 planning. Agents perform no tests, CI, paid calls or Git mutations.

## 7. Existing files and components to inspect

Paths are relative to the repository root. Within each row, names following a directory share that prefix. All are read-only except the explicitly gated paths in section 8.

| Paths | Evidence or interface |
|---|---|
| `AGENTS.md`, applicable nested instructions, `docs/failure-log.md` if present | Approval gates, failures and file scope. Only the root rulebook was found and the log was absent at planning time. |
| `docs/implementation/module-02/` — `checklist.md`, `checklist_completion_summary.md`, `capability_target.md` | Accepted sequence, diagram, final command and closeout evidence |
| `docs/implementation/module-02/task-10/` and `docs/implementation/module-02/task-11/` — each `task.md` and `task_completed_summary.md` | Checkpoint, terminal mapping, evidence identities and limitations |
| `docs/implementation/module-01/checklist_completion_summary.md`, `docs/implementation/module-02/task-07/task_completed_summary.md`, `docs/implementation/module-02/task-08/task_completed_summary.md`, `docs/implementation/module-02/task-09/task_completed_summary.md` | Legacy behavior, verified memory, scope and reservations |
| `src/moonlight/agents/` — `agent_registry.py`, `agent_permissions.py` | Registered planner and grant ceiling |
| `src/moonlight/runtime/` — `execution_context.py`, `agent_loop.py`, `dependency_evaluation.py`, `short_term_memory.py`, `long_term_memory.py`, `execution_budget.py`, `tool_turn.py` | Actual scope reads, first ready step, request phases, recall, cancellation, denial and legacy protocol |
| `src/moonlight/protocol/` — `model_request.py`, `execution_plan.py`, `agent_decision.py`, `decision_json.py` | Counted fields, forward references, strict tagged responses and JSON boundaries |
| `src/moonlight/tools/` — `schemas.py`, `tool_registry.py`, `tool_dispatcher.py` | Typed arguments, original offer, canonical errors and disclosure |
| `examples/module_02_agent.py`, `tests/integration/test_module_02_agent.py`, `tests/integration/test_tool_turn.py`, `tests/runtime/test_agent_loop.py`, `tests/runtime/test_agent_termination.py` | Existing checkpoint, subprocess contract, U01–18, L10 and T11 fixtures and event synchronization |
| `.python-version`, `pyproject.toml`, `uv.lock`, `.github/workflows/ci.yml`, `scripts/check.sh`, `scripts/run_tests.py` | Environment, discovery and checks |

## 8. Files expected to be created or modified

Repository root `/home/danish/projects/Multi-Agent-System/moonlight`. Reuse existing `docs/implementation/module-02/`, `examples/` and `tests/integration/`. No new Python package, deletion, move or rename.

| Order and exact path | Action, location and owner | Purpose, consumer and verification |
|---|---|---|
| 0 · `docs/implementation/module-02/task-12/task.md` | Planner supplies this proposal in **NEW FOLDER** `docs/implementation/module-02/task-12/` | Locked item and target translated into a contract for Dan’s review |
| 1 · `docs/implementation/module-02/task-12/task_summary.md` | Coding agent creates in placed task folder after contract approval | Understanding of this contract for Dan’s separate decision |
| 2 · `examples/module_02_agent.py` | Coding agent modifies existing file and folder after implementation approval | Extend `main`, add `demonstrate`, local scenario runner, callbacks and evidence checks using the real loop. Dan and the integration suite consume the report. |
| 3 · `tests/integration/test_module_02_agent.py` | Coding agent extends existing file in existing package after implementation approval | Add `Module02DemonstrationTests` and section 15 cases against the example. Verified by focused unittest and full discovery. |
| 4 · `docs/implementation/module-02/task-12/task_completed_summary.md` | Coding agent creates in task folder after diff and Dan’s evidence review or for a concrete blocker | Map reviewed files and results to criteria for planner review and Dan’s decision |
| 5 · `docs/implementation/module-02/checklist.md` | Coding agent updates existing file only after independent review, Dan’s acceptance and separate documentation authorization | Preserve approval history and record Task 12 evidence. Planner supplies the module demonstration decision entry for Dan to add. |
| 5 · `docs/implementation/module-02/checklist_completion_summary.md` | Coding agent updates existing file under the same gate | Final integrated record for planner closeout review and Dan’s decision under section 18 |
| Conditional · `docs/failure-log.md` | Coding agent creates in existing `docs/` or appends only when AGENTS.md section 12 applies | Record date, task, failure, confirmed or suspected cause, fix and prevention once per qualifying cause. Preserve prior entries. |

## 9. Architectural requirements

Keep the example a trusted caller of the production loop. Only the model is simulated. Use real in-memory effects and application-owned inputs, including a controlled monotonic clock. The loop owns phase selection and admission, memory owns progress, and the dispatcher owns authorization and validation. Keep imports one-way. No product module may import examples or tests.

Use the existing CLI boundary for repeatable evidence and direct tests of the example’s validation where useful. A single JSON array permits full validation before any success output. Keep expected values independent in tests to detect incorrect reporting. These choices introduce no runtime API or service dependency.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Share fixture setup and repeated evidence checks. Keep scenario differences explicit and avoid a general workflow framework.
- **Architecture.** Preserve trusted callback boundaries, run-local state and one sequential writer.
- **Quality.** Type callbacks and evidence fields, name limits, use descriptive IDs and explain the interrupted-write case.
- **Maintainability.** Preserve existing public names and checkpoint assertions. Follow repository formatting and discovery conventions.
- **Security.** Use synthetic values, scope grants exactly and keep private data out of all output and later requests.
- **Testing.** Exercise actual entry points, observe withheld calls and verify retained charges. Never weaken earlier assertions.
- **Change management.** Inspect tracked, staged and untracked work. Protect unrelated edits and stop for Dan before expanding scope or changing interfaces.

## 11. Required inputs and outputs

Keep `main(args: Sequence[str]) -> int` and `checkpoint() -> dict[str, object]` (async). Add async `demonstrate() -> list[dict[str, object]]` or an equivalent precisely typed row list. No user input beyond the command. Use `planning.planner`, objective “Plan a user authentication feature”, a scoped planning assignment and `tasks:create` only for the exact run, project, task and agent tuple when permitted.

Return a planning document with `steps` containing `step_id`, a nonblank task-specific `instruction` and `depends_on`. Use these fixed synthetic records. The ID and prerequisites belong to the plan and must stay outside the four tool arguments.

| ID | Prerequisites | title | description | department | priority |
|---|---|---|---|---|---|
| design | none | Design authentication | Define sign-in and session requirements. | planning | high |
| api | design | Plan authentication API | Specify sign-in and session endpoints. | engineering | high |
| ui | design | Plan authentication UI | Specify sign-in forms and error states. | engineering | normal |
| review | api, ui | Plan authentication review | Check API and UI against the agreed design. | quality | normal |

Use the existing tagged `tool` proposal with `name="create_task"` and `arguments`, then a valid `final` with a nonblank answer. Use the checkpoint’s serialized character count proxy over each complete request, reserve 512 output tokens, use an 8,000-token window, rates 1 input and 2 output, and generous cumulative caps (10 steps, 80,000 tokens, 160,000 cost units, 30 seconds, one consecutive identical tool call). Override only the relevant limits or inputs for each fault.

Each JSON row has exactly the following fields. Use section 15 order, one row per named scenario, no duplicates. Only synthetic task records are public here.

| Fields | Source and type |
|---|---|
| `scenario`, `status`, `reason` | Fixed scenario ID and actual Task 11 status and reason strings |
| `tool_error_code`, `stop_reason` | Canonical tool code and budget stop reason respectively, otherwise JSON null |
| `completed_step_ids`, `records` | Actual committed ID array and actual ordered array of four-field handler writes, including any unverified write |
| `model_calls`, `handler_calls`, `verifier_calls`, `admitted_steps`, `tokens`, `cost_units` | Nonnegative integers from entry counters and final budget snapshot |
| `knowledge_seen` | Boolean indicating whether the approved fact appeared in an admitted, counted request delivered to the responder |

For example, the success row has `status="completed"`, `reason="final_answer"`, both optional codes null, `knowledge_seen=true`, counts 6/4/4 and 10 admissions. Check internally that only completion carries an answer. Never print answer text.

## 12. Dependencies and integration requirements

The checkout pins managed Python 3.11.18, uv 0.14.0, Ruff 0.17.8 and basedpyright 1.40.3. Declared Pydantic `>=2,<3` resolves to 2.14.4 with pydantic-core 2.50.5. NumPy `>=2.4.6` resolves to 2.4.6 on Python 3.11 and is unnecessary here. These are inspected pins and lock resolutions.

Use existing dependencies and standard library facilities. CI already runs `./scripts/check.sh`, checks examples and discovers integration tests. No dependency, config, migration, external service or rollback procedure is needed. In-memory state ends with the process.

## 13. Error handling requirements

Section 15 fixes the expected event and stop for each scenario. Build failure precedes admission. Tool admission precedes original visibility, fresh grants and validation. A denied call never enters its callback. Retain earlier charges and writes. No retry, refund, rollback or additional call after a terminal event.

For cancellation, run the loop in a child task. Signal an asyncio event after the first append and suspend the handler before return. Cancel the child after the signal. Capture `AgentLoopCancelled.result` immediately around the loop await and re-raise. Observe actual child cancellation in the controlling scenario, then report the captured evidence. Bound waits, clean up the child and propagate unrelated cancellation. Never convert a timeout into expected cancellation.

An expected negative outcome passes only with its matching evidence. A mismatch, missing row, unexpected exception or timeout must yield exit 1, empty stdout and a fixed safe stderr diagnostic. Unknown, missing or extra arguments yield usage on stderr and exit 2 without starting work. Preserve the existing checkpoint failure behavior. Successful commands exit 0 with JSON only and empty stderr.

## 14. Security requirements

Keep grants, handlers, approved facts, trusted step bindings and verification outside model control. Use a synthetic private marker in handler returns and faults. Inspect all counted and delivered requests and both output streams for leakage. Only canonical public observations such as `{"ok":true}` may carry handler outcomes into memory. Do not print prompts, raw replies, private receipts, blocked text, exceptions or the stored fact. Do not expose a fault-injection CLI or accept arbitrary paths, credentials or commands.

## 15. Testing instructions

The coding agent writes ten new unittest methods T12-01–10, one per ID. Dan alone executes them. Use subtests for grouped cases. For T12-01–08 invoke the real `demonstrate` subprocess from the root with `sys.executable`, captured streams and a bounded timeout as in L10-11. A single shared subprocess result is sufficient. Require exit 0, empty stderr, exact row set, order, types and fields. Compare against independent test expectations, including full record contents. Never import expected rows from the example.

The following table specifies all 19 rows in order. Counts mean **model entries / handler entries / verifier entries / admissions**. Unless specified, use the standard plan, no knowledge store, and expect no writes, no verified IDs, no optional codes and no further calls. Each listed fault occurs at the first applicable point. Only success sees the approved fact.

| Test and criterion | Scenario and controlled input | Expected terminal evidence and effects | Counts |
|---|---|---|---|
| T12-01 · A,B | `success` — use the seeded store and normal plan | `completed/final_answer`. Exact four records and IDs in section 11 order. Check prior observations and progress in each later action and final request, both branch effects before review, knowledge in each counted action and final request. | 6/4/4/10 |
| T12-02 · B | `other_project` — same store and agent, different project and run. Confirm direct recall raises `PermissionError`, then run with that store | `failed/request_failed`. Planning has no recalled fact. First action construction fails before counting or responder entry. | 1/0/0/1 |
| T12-03 · A | `unknown_prerequisite` — reference an undeclared ID in the plan | `failed/invalid_plan` before any action | 1/0/0/1 |
| T12-03 · A | `cycle` — make design depend on review | `failed/invalid_plan` before any action | 1/0/0/1 |
| T12-03 · A | `early_final` — propose final at the api action | `failed/premature_final`. Only design written and verified. | 3/1/1/4 |
| T12-04 · C | `hidden` — withhold the grant at action build, grant it after observing the empty offer and propose valid create_task | `failed/tool_error`, `TOOL_UNAVAILABLE`. A later grant cannot expand the original offer. | 2/0/0/3 |
| T12-04 · C | `revoked` — observe the offered tool, revoke before returning valid arguments and observe the fresh permission read | `failed/tool_error`, `TOOL_UNAVAILABLE` | 2/0/0/3 |
| T12-04 · C | `invalid_arguments` — authorized, valid envelope, add a forbidden argument | `failed/tool_error`, `INVALID_ARGUMENTS` | 2/0/0/3 |
| T12-05 · C | `malformed` — return a tagged tool decision missing arguments | `failed/invalid_decision` before tool admission | 2/0/0/2 |
| T12-05 · C | `blocked` — return valid blocked decision with a private synthetic reason | `blocked/model_blocked`. No model reason disclosed. | 2/0/0/2 |
| T12-06 · A,C | `tool_failure` — first handler raises before writing | `failed/tool_error`, `TOOL_FAILED`. No verifier or replay. | 2/1/0/3 |
| T12-06 · A,C | `missing_effect` — declare design, api, review, ui with unchanged edges. Acknowledge ui without writing | `failed/effect_unverified`. Only design and api written and verified. Third action selects ui despite earlier declaration of review. Review never runs. | 4/3/3/7 |
| T12-07 · D | `oversized` — set context window to 513 with reserve 512 | `failed/request_failed`. Planning counted, never admitted. Zero tokens and cost. | 0/0/0/0 |
| T12-07 · D | `steps` — cap steps at two | Deny first tool, stop reason `steps` | 2/0/0/2 |
| T12-07 · D | `tokens` — cap tokens at one | Deny planning, stop reason `tokens` | 0/0/0/0 |
| T12-07 · D | `cost` — cap cost units at one | Deny planning, stop reason `cost` | 0/0/0/0 |
| T12-07 · D | `duration` — advance the controlled clock to the exact duration limit during planning | Deny first action model admission, stop reason `duration`. No sleeping. | 1/0/0/1 |
| T12-07 · D | `repetition` — return identical design arguments again for api | Deny second tool, stop reason `repetition`. Only design written and verified. | 3/1/1/4 |
| T12-08 · D | `cancelled` — interrupt after the design write per section 13 | `cancelled/cancelled`. One design record, zero verified IDs, no verifier, replay or follow-up. | 2/1/0/3 |

All five budget denials require `budget_exhausted/budget_denied` and the exact first stop reason. For every row, the example must independently reconcile the snapshot with the sum of admitted request counts plus 512 tokens per model entry and input counts plus 1,024 cost units per model entry. Tools consume steps only, including admitted proposals rejected before handler entry. Tests check zero charges without model entry and, otherwise, positive input charges and `cost_units == tokens + 512 * model_calls`. Inspect reconciliation against actual counted requests and the call sequence during review.

| Test and criterion | Steps and expected result |
|---|---|
| T12-09 · E | Exercise the example’s actual evidence check with a copy of valid observed data. Separately remove a row, change a count and substitute a wrong write. Each mismatch must fail validation. Exercise the command’s failure mapping through a local example-level test seam if needed. Require exit 1, no partial stdout and a safe diagnostic without private markers. Keep production components real. |
| T12-10 · E | Invoke the script with no command, an unknown command and extra arguments. Each returns 2 with usage only on stderr. Repeat the valid demonstration in a fresh process and compare parsed results to the first run, including unchanged counts and no private markers. |

Existing L10-11 checks the exact checkpoint. Retain U01–18, L10-01–11, T11-01–18 and all other baseline IDs. Inspect the real loop call, callback binding, private marker checks, scenario isolation, lack of replay and CLI failure handling. Prior suites cover parser limits, accounting precedence and interleaving. Valid plans cannot naturally reach the defensive no-ready-step guard. Do not replace the evaluator to force that path. No databases, network, throughput or distributed concurrency are involved.

### Dan’s verification handoff

Use Bash from `/home/danish/projects/Multi-Agent-System/moonlight` with uv 0.14.0 and access to the pinned managed Python and locked dev dependencies. The existing check script performs setup. Record each exit immediately.

```bash
git rev-parse HEAD
git status --short
git hash-object examples/module_02_agent.py tests/integration/test_module_02_agent.py
./scripts/check.sh
echo $?
uv run --no-sync python -m unittest -v tests.integration.test_module_02_agent tests.integration.test_tool_turn
echo $?
uv run --no-sync python examples/module_02_agent.py checkpoint
echo $?
uv run --no-sync python examples/module_02_agent.py demonstrate
echo $?
```

Expect exit 0 throughout, setup and all four phases passing, zero type warnings, **29 focused methods** (10 new, L10-11 and 18 legacy) and **303 full-suite methods** (293 retained plus 10). Reconcile any baseline drift by ID. Require zero failures, errors, skips, discovery errors, expected failures and unexpected successes. Checkpoint JSON must still show `requirements, verification`, both exact records, four model calls, two handlers and six admissions. Demonstration output must match all 19 rows.

Request Dan’s tested revision, status, both file identities, test IDs, collected/run/pass/fail/error/skip counts, warnings, setup and phase results, exit statuses, both JSON outputs, confirmation of earlier demonstration results and sanitized failures. Distinguish setup from product or test defects. Match any Dan-supplied hosted results to the reviewed candidate. Identify stale evidence and supply reruns after edits or formatting. Neither agent triggers checks.

## 16. Expected results and gains

Dan can inspect four real planning effects, the join between two branches, approved knowledge reuse and isolation, and the precise point each negative run stopped. The same demonstration runs under existing CI discovery. This establishes the bounded planning worker’s integration before later workflows consume it. It does not establish that the authentication feature has been implemented or independently tested.

## 17. Acceptance criteria

- **A · Planning and effects.** T12-01, 03 and 06 prove counted decomposition, selected ready steps, join ordering, fresh matching writes and final completion only after verification. Inspect the application verifier and real loop binding.
- **B · Memory and isolation.** T12-01–02 and 10 show a separate source run, actual same-scope counted recall, canonical observations, committed progress and rejection of foreign recall without leakage.
- **C · Authority and failure.** T12-04–06 show original visibility, revocation, strict arguments, malformed and blocked outcomes, failure and missing effects at the specified boundaries. Inspect all requests and output for private data.
- **D · Accounting and cancellation.** T12-07–08 and every row’s counters match section 15. No denied entry, refund, replay or false completion. Interrupted write and propagated cancellation are independently observed.
- **E · Command and regression.** T12-01–10, L10-11, U01–18, full baseline retention, both commands and all required checks pass on the reviewed candidate. Report mismatches fail safely. Diff inspection confirms section 8 scope and the completion report compares actual connections with the approved diagram.

## 18. Completion checklist

- [ ] Dan approves this contract. Coding agent reads it, applicable instructions and current evidence. Inspect status, tracked and cached diffs excluding the reserved root planning file per AGENTS.md. Protect unrelated changes.
- [ ] Create only `docs/implementation/module-02/task-12/task_summary.md` with eleven items covering objective, observable behavior, approach and order, exact existing paths and reasons, exact new paths and reasons, practices, exclusions, tests and commands with expectations, acceptance outcomes, risks or questions, and deviations. Use “None” where applicable. End with **Awaiting Dan’s approval to implement this task.** End the turn. No setup, code, formatting or tests. A correction restarts this stop.
- [ ] After Dan separately approves the latest report, recheck the tree, edit only the two Python files in order, write the tests and inspect all changed or new lines. Follow AGENTS.md for any permitted formatting. Stop before any material change, conflicting edit or unlisted file.
- [ ] Give Dan section 15’s commands and evidence requirements. Say **Awaiting Dan’s test results** and stop.
- [ ] Compare Dan’s results and candidate identities against A–E. Record the diagram comparison, including actual paths, phase-specific recall, verified effects, cancellation propagation and all stop paths. Report differences without editing the target. If the demonstration fails, report the evidence and wait for Dan’s decision on the planner’s proposed correction.
- [ ] Write `docs/implementation/module-02/task-12/task_completed_summary.md` with implementation summary, created/modified/deleted paths, criterion mapping separating inspection from Dan’s evidence, revision and fingerprints, commands, counts, exits, edge cases, security, regressions, deviations and approvals, remaining issues and exactly one status from AGENTS.md. Use `COMPLETED` or `COMPLETED WITH KNOWN ISSUES` only with all mandatory evidence, `BLOCKED` for missing required evidence or other blockers and `FAILED` for confirmed mandatory failure. Apply the conditional failure-log rule. **Stop after the report.**
- [ ] Wait for independent planner review, Dan’s explicit Task 12 acceptance and separate authorization to update both module documents. Recover missing history from each relevant earlier contract’s section 18, completion report and approval evidence. Ask Dan about unresolved discrepancies before recording affected outcomes.
- [ ] Only then update `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md`. Preserve earlier records. Cover approved revision and changes, objective, overview, all 12 outcomes, affected files and current component paths, delivered capabilities, integrated command evidence, checkpoint, earlier regressions, approvals, limitations, issues, unresolved risks and accurate checklist status. Distinguish task acceptance from module acceptance. Stop again.
- [ ] Planner independently reviews closeout and compares the diagram to actual code. Dan records the planner-supplied result and decision entry. Module progression requires Dan’s reported successful demonstration and earlier regressions, acceptance and explicit authorization. No Module 03 preview or work under this contract.

## 19. Known constraints and assumptions

The target’s Task 09 baseline and PLANNED labels are historical. Accepted Tasks 10–11 already provide the checkpoint, counted plan, effect handoff and terminal classification. The loop reads approved knowledge only while building action and final requests. Foreign recall therefore fails after one planning admission. Duration applies at admission. Cancellation evidence is available at the immediate loop boundary after budget setup. A write can survive interruption without verified completion.

The JSON schema, fixed synthetic records, scenario order and test grouping are proposed for Dan’s approval within the locked target. The counter estimates serialized size and cost in fixture units. The demonstration cannot establish live-model reliability, durable recovery, workspace isolation, engineering execution, independent feature verification or delivery of a reviewable diff. If the accepted runtime cannot meet the target, stop and propose the smallest correction to Dan. Do not enlarge this task or weaken the target.
