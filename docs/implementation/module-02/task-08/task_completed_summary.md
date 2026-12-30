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
| Created and updated | `docs/implementation/module-02/task-08/task_completed_summary.md` | Records candidate inspection, local results and hosted verification. |

Deletions. None. The Task 08 contract was already present in the working tree before the understanding stage.

## 3. Verification

### Dan’s reported results

| Command | Supplied outcome |
|---|---|
| `./scripts/check.sh`, followed by `echo $?` | Exit `0` and summary of four passing phases. All 246 discovered tests ran and passed in 0.492 seconds. Zero failures, errors, skips, expected failures, unexpected successes and discovery errors. The excerpt omits setup output, type diagnostics and the full-suite test IDs. |
| `uv run --no-sync python -m unittest -v tests.runtime.test_long_term_memory`, followed by `echo $?` | Exit `0`. All 16 named cases K01–K16 passed in 0.013 seconds, with `OK` and no warnings in the supplied focused output. All names match the reviewed test module. |

### Candidate inspection

At handoff and initial evidence review, the local branch was `main` at `2de114763d81233b97d241d58e4ac3dfc7f79587`. The checkout had the tracked short-term memory edit and the untracked Task 08 contract, understanding report, store and test module. The index was clean. Before the hosted verification update, the local branch `module-02-task-08` was clean at `bd7f5f8204f7261bfd26fa36687b8623d381205a`. Its three Python blob IDs match the implementation handoff. The supplied local test excerpt omitted the tested revision, working-tree state and blob IDs. The hosted run establishes the tested candidate identity independently.

| File | Reviewed Git blob |
|---|---|
| `src/moonlight/runtime/long_term_memory.py` | `60a52447581354d0c45ef6ecd213085cdecf0fa4` |
| `src/moonlight/runtime/short_term_memory.py` | `13e837ea9aa4c3a1eda793df2ae2522c6a9f803e` |
| `tests/runtime/test_long_term_memory.py` | `c97c586eec22e79bfb125b902aa9127839431693` |

Source inspection confirmed that the store retains the two scope strings and the immutable fact tuple. Exact type and scope checks precede writes and request callbacks. Diagnostics use fixed text. Request projection reads current knowledge once and leaves the existing builder responsible for tool selection and the complete token count. The diff contains no dispatch, CLI, dependency or existing test changes. The coding agent did not run checks.

### Hosted CI evidence

PR #6 ran `./scripts/check.sh` at merge checkout `c5dda78611b58db2434f96e2ed84153debb98c5e`. The job log records the exact checkout SHA, uv 0.14.0, managed CPython 3.11.18, Ruff 0.17.8 and basedpyright 1.40.3. Setup, lint, formatting, types and tests each passed with exit `0`. Basedpyright reported zero errors, warnings and notes. All 246 discovered tests ran and passed in 0.387 seconds with zero failures, errors, skips, expected failures, unexpected successes and discovery errors. [PR #6 GitHub Actions job](https://github.com/danishshaikh06/Moonlight/actions/runs/52762947473/job/163308068054?pr=6)

GitHub returned the same three Python blob IDs shown above at the tested merge checkout. The comparison between Task 08 commit `bd7f5f8204f7261bfd26fa36687b8623d381205a` and the merge checkout showed zero file differences. [GitHub commit comparison](https://github.com/danishshaikh06/Moonlight/compare/bd7f5f8204f7261bfd26fa36687b8623d381205a...c5dda78611b58db2434f96e2ed84153debb98c5e)

Comparing the fully qualified passing test IDs in the two hosted logs confirmed that PR #6 retained all 230 distinct Task 07 baseline IDs, including H01–H18, and added exactly K01–K16. This resolves the candidate identity, setup, type warning and regression evidence gaps recorded at initial review. [Task 07 baseline job](https://github.com/danishshaikh06/Moonlight/actions/runs/52757780300/job/163290495647?pr=5)

### Acceptance criteria

| Criterion | Evidence and outcome |
|---|---|
| A | Met. Source inspection and K01–K04, K09, K11 and K13 passes support exact project and agent isolation, independent instances and cross-run reuse. |
| B | Met. Source inspection and K02 and K05–K09 passes support explicit approval, exact text validation, capacity, duplicate handling, withdrawal and atomic rejection. |
| C | Met. Source inspection and K10–K16 passes support optional projection, ordering, lookup before callbacks, current grants, budget boundaries and error propagation. All 18 unchanged Task 07 cases passed in the hosted suite. |
| D | Met. Source inspection and K03–K05, K11, K13–K14 and K16 passes support denial before disclosure and separation of explicitly approved text from authority, progress and run history. |
| E | Met. The diff and approval match the authorized scope. The tested checkout matches the reviewed candidate, all four hosted phases passed, and the 246 hosted passes include all 230 baseline IDs and the same 16 named tests that passed locally. |

## 4. Deviations

None.

## 5. Remaining issues

No implementation defects were reported or identified by inspection. The application owns scope authorization, content screening and sequential access. Withdrawal affects subsequent reads and builds. A full fact snapshot can exceed the destination budget even at zero history depth. Planner review, Dan's acceptance and authorization to update the module documents are pending.

## 6. Final status

**COMPLETED**
