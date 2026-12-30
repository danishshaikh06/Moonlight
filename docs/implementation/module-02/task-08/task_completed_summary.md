# Moonlight Module 02 Task 08 verification report

## 1. Implementation summary

`LongTermMemory` holds explicitly approved facts in an immutable snapshot scoped to one exact project and registered agent. Runs in that scope can add, recall and withdraw facts. `ShortTermMemory.build_request` can include a fresh snapshot as task data before the destination run's progress and observations. The destination run still supplies its current grants and token limits. Dan authorized implementation of contract revision 1 against the understanding report.

## 2. Files changed

| Action | Path | Purpose |
|---|---|---|
| Created | `src/moonlight/runtime/long_term_memory.py` | Implements scoped storage, validation, bounded insertion and withdrawal. |
| Modified | `src/moonlight/runtime/short_term_memory.py` | Adds optional request projection through the existing request builder. |
| Created | `tests/runtime/test_long_term_memory.py` | Adds focused tests K01–K16 using real runtime components and deterministic callbacks. |
| Created | `docs/implementation/module-02/task-08/task_summary.md` | Records the understanding Dan approved before implementation. |
| Created | `docs/implementation/module-02/task-08/task_completed_summary.md` | Records candidate inspection, supplied results and outstanding evidence. |

Deletions. None. The Task 08 contract was already present in the working tree before the understanding stage.

## 3. Verification

### Dan’s reported results

| Command | Supplied outcome |
|---|---|
| `./scripts/check.sh`, followed by `echo $?` | Exit `0` and summary of four passing phases. All 246 discovered tests ran and passed in 0.492 seconds. Zero failures, errors, skips, expected failures, unexpected successes and discovery errors. The excerpt omits setup output, type diagnostics and the full-suite test IDs. |
| `uv run --no-sync python -m unittest -v tests.runtime.test_long_term_memory`, followed by `echo $?` | Exit `0`. All 16 named cases K01–K16 passed in 0.013 seconds, with `OK` and no warnings in the supplied focused output. All names match the reviewed test module. |

### Candidate inspection

At handoff and evidence review, the local branch was `main` at `2de114763d81233b97d241d58e4ac3dfc7f79587`. The checkout had the tracked short-term memory edit and the untracked Task 08 contract, understanding report, store and test module. The index was clean. The current Python blob IDs match the implementation handoff. These IDs describe the reviewed checkout. The supplied test excerpt did not include the tested revision, working-tree state or blob IDs.

| File | Reviewed Git blob |
|---|---|
| `src/moonlight/runtime/long_term_memory.py` | `60a52447581354d0c45ef6ecd213085cdecf0fa4` |
| `src/moonlight/runtime/short_term_memory.py` | `13e837ea9aa4c3a1eda793df2ae2522c6a9f803e` |
| `tests/runtime/test_long_term_memory.py` | `c97c586eec22e79bfb125b902aa9127839431693` |

Source inspection confirmed that the store retains the two scope strings and the immutable fact tuple. Exact type and scope checks precede writes and request callbacks. Diagnostics use fixed text. Request projection reads current knowledge once and leaves the existing builder responsible for tool selection and the complete token count. The diff contains no dispatch, CLI, dependency or existing test changes. The coding agent did not run checks.

### Acceptance criteria

| Criterion | Evidence and outcome |
|---|---|
| A | Source inspection and reported K01–K04, K09, K11 and K13 passes support exact project and agent isolation, independent instances and cross-run reuse. Tested candidate identity is pending. |
| B | Source inspection and reported K02 and K05–K09 passes support explicit approval, exact text validation, capacity, duplicate handling, withdrawal and atomic rejection. Tested candidate identity is pending. |
| C | Source inspection and reported K10–K16 passes support optional projection, ordering, lookup before callbacks, current grants, budget boundaries and error propagation. H01–H18 are unchanged in the candidate. The aggregate full-suite result matches the expected count, and the full-suite IDs are pending. |
| D | Source inspection and reported K03–K05, K11, K13–K14 and K16 passes support denial before disclosure, no automatic promotion and separation of stored text from authority, progress and run history. Tested candidate identity is pending. |
| E | The diff and approval match the authorized scope. Both supplied exit codes are zero and the focused names match. Matching execution evidence requires the tested revision, working-tree state, three blob IDs, setup and type-warning output, the full regression IDs, and matching hosted evidence if applicable. |

## 4. Deviations

None.

## 5. Remaining issues

No implementation defects were reported or identified by inspection. The completion decision awaits the missing test provenance and regression evidence above. No Task 08 hosted run was supplied. The application owns scope authorization, content screening and sequential access. Withdrawal affects subsequent reads and builds. A full fact snapshot can exceed the destination budget even at zero history depth.

## 6. Final status

**BLOCKED**
