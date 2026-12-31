# Module 02 · Task 12 · Understanding report

## 1. Task ID and objective

Task 12, contract revision 1, extends the offline Module 02 example so Dan can compare a single planning agent’s actual authentication-planning writes, verified progress, spending and terminal outcomes.

## 2. Observable functionality

`demonstrate` prints one ordered JSON array of 19 observed scenario rows with the exact contract fields. Success shows `design`, `api`, `ui`, and `review` with four verified writes, six model calls, four handler calls, four verifier calls, ten admissions and approved knowledge. A report mismatch yields exit 1, empty stdout and a fixed safe stderr diagnostic. Invalid command arguments yield exit 2 with usage on stderr. The existing checkpoint retains its exact success output and failure diagnostic.

## 3. Implementation approach and sequence

After approval, recheck the checkout and extend the example first. Drive the production loop once per scenario with a fresh execution context, scoped grants, controlled clock, typed in-memory handler and scripted responder. Seed approved memory under a separate source run. Capture counted requests, delivered requests, permission reads, callback entries, writes and verification in sequence. Reuse `matches_fresh_write` at the captured position for the selected step. For cancellation, suspend after the first append, capture and re-raise `AgentLoopCancelled` at the child’s loop boundary and confirm the child was cancelled. Validate the rows and reconcile the actual admitted input counts and output reserves before emitting JSON. Then extend the integration tests and review both diffs.

## 4. Existing files to modify

- `examples/module_02_agent.py` gains `demonstrate`, local scenario execution and evidence validation, and command routing.
- `tests/integration/test_module_02_agent.py` gains `Module02DemonstrationTests` with ten integration methods and keeps L10-11.
- `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md` are later closeout updates gated on independent planner review, Dan’s acceptance and separate documentation authorization.

## 5. New files to create

- `docs/implementation/module-02/task-12/task_summary.md` records this understanding for approval.
- `docs/implementation/module-02/task-12/task_completed_summary.md` records the reviewed implementation and verification evidence or a concrete blocker at the reporting stage.
- `docs/failure-log.md` is conditional on a qualifying failure under AGENTS.md section 12. The implementation uses the existing Python files and packages.

## 6. Engineering practices

Keep run state local and sequential. Let the production loop select ready steps, the dispatcher enforce tool authority, and the verifier check actual typed writes. Use independent expectations and track fixture discrepancies outside callbacks. Check counted and delivered requests against one another and inspect both output streams for synthetic private data. Reuse the pinned Python 3.11.18 and uv 0.14.0 environment and the existing check and discovery configuration.

## 7. Explicit exclusions

Scope excludes product runtime, the installed CLI, prior reports and tests, the capability diagram, dependencies, CI, live services, durable storage, authentication implementation and Module 03. Avoid a second loop, a preloaded plan, dispatch through `run_tool_turn`, inferred writes or charges, acknowledgment-based completion, automatic retry or rollback, and Python `assert` as command validation.

## 8. Tests and Dan’s commands

T12-01–08 use the real subprocess with captured streams and a bounded timeout. Check every row’s order, schema, counts, costs, records and verified IDs against independent expectations. T12-01 covers the verified join and scoped recall. T12-02 covers foreign recall. T12-03 covers invalid prerequisites, a cycle and early final. T12-04 covers hidden and revoked tools and strict arguments. T12-05 covers malformed and blocked decisions. T12-06 covers handler failure and an acknowledgment without a write while the join is still blocked. T12-07 covers oversized requests and the five budget denials. T12-08 covers an interrupted write with retained charges and no verified progress. T12-09 exercises the real evidence validator with a missing row, wrong count and wrong write, and checks safe failure output. T12-10 checks invalid arguments and repeatability in a fresh process.

Dan runs the following from `/home/danish/projects/Multi-Agent-System/moonlight` with Bash, uv 0.14.0 and access to the managed Python and locked dev dependencies. Record each verification command’s exit status immediately.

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

Expect exit 0 for all verification commands, four check phases passing after setup, zero type warnings, 29 focused and 303 full-suite methods, and zero failures, errors, skips, expected failures, unexpected successes or discovery errors. The checkpoint reports `requirements, verification`, both exact records and counts of four model calls, two handler calls and six admissions. The demonstration matches all 19 rows. The later handoff will request candidate identities, test IDs and counts, warnings, setup and phase results, exits, both JSON outputs, prior regression confirmation and sanitized failure details.

## 9. Expected acceptance evidence

- **A** · Counted decomposition, selection of ready steps, both verified branches before the join, and final completion after matching effects.
- **B** · Approved knowledge from a separate source run appears in same-scope counted action and final requests. Foreign recall fails after planning and before first action counting. Later requests carry canonical observations and committed progress.
- **C** · Original visibility, fresh grants and strict arguments hold at their specified boundaries. Malformed and blocked replies, tool failure and missing effects stop at the expected point with private data confined to its source.
- **D** · Actual entries and reservations reconcile for each row. The first denial withholds its call. Cancellation propagates after the first write with retained charges and zero verified steps.
- **E** · Both commands, T12-01–10 and the retained regressions pass on Dan’s tested candidate. The reviewed diff stays within the two Python files, and the completion report maps actual connections and stop paths to the capability diagram.

## 10. Ambiguities, risks and checkout findings

The checkout is `main` at `a99d7208c7d5bdb33de770c68c29562dadf1302e`. Before this report, the only uncommitted file was untracked `docs/implementation/module-02/task-12/task.md`. Both tracked and staged diffs were empty. No applicable nested rulebooks were found. The four Task 11 Python fingerprints and the Task 10 integration test fingerprint match the historical reports. The 293 passing methods are historical evidence.

The contract still displays `PROPOSED`. Dan’s current instruction authorizes the understanding report only. No implementation conflict surfaced in inspection. The runtime checks duration at admission and can retain an interrupted write without advancing verified progress. Bounded child cleanup must distinguish the deliberate cancellation from a timeout or cancellation of the controller. The defensive no-ready-step guard is outside these valid-plan scenarios and remains an inspection path.

## 11. Proposed deviations and reasons

None.

**Awaiting Dan’s approval to implement this task.**
