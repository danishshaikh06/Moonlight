# Moonlight Module 02 Task 08 understanding report

## 1. Task ID and objective

Implement the Long-Term Memory Boundary in contract revision 1 so trusted application code can share approved project conventions between runs for the same registered agent.

## 2. Observable functionality

A fresh store starts empty and binds one exact project and agent pair. Matching runs can append explicitly approved facts, recall immutable snapshots in insertion order, and withdraw exact matches. A store holds up to 16 distinct printable, nonblank facts of 1–512 characters and preserves their spelling. Duplicate approval at capacity and withdrawal of a missing fact succeed without changing the snapshot. Other scopes receive `PermissionError`. A destination run can opt in to fresh `Project knowledge: ` lines after its base facts and before its progress and observations. Depth zero suppresses only observations.

## 3. Implementation approach and sequence

After approval, recheck the tree, then build `LongTermMemory` around the two scope strings from `execution.context` and a private tuple. Check exact execution type and scope before approval, fact validation, duplicate detection and capacity checks as applicable. Publish a replacement tuple only after validation. In `ShortTermMemory.build_request`, keep the existing depth and counter checks, validate the optional store's exact type, and recall once using the bound execution before reading grants. Extend the fresh facts list and reuse `dataclasses.replace` on the inner `AgentContext`, one fresh grant read and one complete request count through the existing builder. Add the focused tests, inspect the diff and new files, and capture the three candidate blob IDs for Dan's handoff.

## 4. Existing files to modify

- `src/moonlight/runtime/short_term_memory.py` — add the keyword-only `long_term_memory` option to `build_request` and make the supporting import and docstring edits.
- `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md` — record the verified outcome and approval history only after planner review, Dan's acceptance and separate documentation authorization.

## 5. New files to create

- `docs/implementation/module-02/task-08/task_summary.md` — this understanding report.
- `src/moonlight/runtime/long_term_memory.py` — bounded store, limits and validation after implementation approval.
- `tests/runtime/test_long_term_memory.py` — the 16 focused `unittest` methods after implementation approval.
- `docs/implementation/module-02/task-08/task_completed_summary.md` — criterion-level review after Dan supplies evidence, or when reporting a concrete blocker.
- `docs/failure-log.md` — only if a failure qualifies under `AGENTS.md` section 12. The file is currently absent.

## 6. Engineering practices

Keep dependencies one-way from short-term memory through long-term memory to execution context. Use fixed diagnostics, retain only scope strings and facts, and keep approved text in task data. Validate before publishing a write or invoking either request callback. Preserve existing caller behavior, exception identity and authority checks. Use the current Python and lockfile pins with no dependency or discovery changes.

## 7. Explicit exclusions

Exclude automatic promotion of facts or run history, scope overrides or normalization, cross-agent sharing, logging stored data, tool exposure, automatic eviction, persistence, shared global state and concurrent writers. Leave the existing request builder, dispatcher, CLI, loop, cumulative budgets and prior tests outside the change. Add no fallback, trimming or retry when request assembly fails.

## 8. Tests for Dan

Write exactly K01–K16 with subtests for variants. K01–K04 cover exact types, cross-run reuse and scope isolation. K05–K09 cover approval, fact validation, limits, duplicates and withdrawal. K10–K14 cover optional projection, fact order, state isolation, denial before callbacks, fresh grants and protection against disclosure or authority changes. K15–K16 cover exact fit, overflow, callback ordering, malformed grants, cancellation and successful recovery through an explicit later build. Use real contexts, plan parsing, short-term memory and request assembly with local deterministic callbacks.

Dan runs these commands from `/home/danish/projects/Multi-Agent-System/moonlight` in Bash with uv 0.14.0 and access to managed Python 3.11.18 and the locked packages.

```bash
git rev-parse HEAD
git status --short
git hash-object src/moonlight/runtime/long_term_memory.py src/moonlight/runtime/short_term_memory.py tests/runtime/test_long_term_memory.py
./scripts/check.sh
echo $?
uv run --no-sync python -m unittest -v tests.runtime.test_long_term_memory
echo $?
```

Expect setup and all four phases to pass, both exits to be zero, and zero type warnings, failures, errors, skips, expected failures, unexpected successes or discovery errors. The full suite should run 246 tests and retain all 230 prior IDs, including H01–H18. The focused suite should pass all 16. Compare Dan's command outputs, counts, warnings, revision, working-tree state and blob IDs with the candidate, and match any applicable Dan-triggered CI to its tested checkout and regression IDs.

## 9. Expected acceptance results

A is supported by exact scope isolation, immutable reads and independent stores. B is supported by explicit approval, bounded deterministic writes and unchanged state on rejection. C is supported by fresh ordered projection, preserved request semantics and one count. D is supported by denial before disclosure and separation of knowledge from history and authority. E requires the approved file scope, matching fingerprints, focused and regression results, and applicable CI evidence. These are expected outcomes. Task 08 checks were not run during understanding.

## 10. Ambiguities, risks and checkout findings

No material conflict found. `main` is at `2de114763d81233b97d241d58e4ac3dfc7f79587`. Before this report, the only worktree change was Dan's untracked Task 08 contract. There were no staged or unstaged tracked changes or applicable nested instructions. Both module records confirm acceptance of Tasks 03 and 07. The current Task 07 source and test blob IDs match its report, which records 230 historical passes. The lock and check configuration match the specified pins, including NumPy 2.4.6 for Python 3.11. Trusted application code owns scope and content approval, sensitivity checks, lifetime and sequential access. A full fact snapshot can exceed the budget even at zero history depth. Withdrawal affects future reads and builds only.

## 11. Proposed deviations

None.

**Awaiting Dan’s approval to implement this task.**
