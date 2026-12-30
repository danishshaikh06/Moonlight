# Moonlight Module 02 Task 07 verification report

## 1. Implementation summary

`ShortTermMemory` binds one trusted execution and validated plan. It keeps at most 16 public tool-attempt records and preserves verified completions in a separate, immutable dependency snapshot. Requests include the original facts, any completed IDs in plan order and the selected recent observations. Each build refreshes the bound permissions and counts the complete request once using the original context window and output reserve.

Dan authorized implementation of contract revision 1 against the [understanding report](task_summary.md).

## 2. Files changed

| Action | Path | Purpose |
|---|---|---|
| Created | `src/moonlight/runtime/short_term_memory.py` | Adds the bound memory API, immutable records, progress tracking and request projection. |
| Created | `tests/runtime/test_short_term_memory.py` | Adds 18 unittest methods covering validation, retention, isolation, request limits and real parser and dispatcher integration. |
| Created | `docs/implementation/module-02/task-07/task_summary.md` | Records the scope Dan approved for implementation. |
| Created | `docs/implementation/module-02/task-07/task_completed_summary.md` | Records the candidate review, local test output and outstanding verification. |

Existing files modified or deleted by this task. None.

## 3. Verification

### Dan’s local results

| Command | Observed in the supplied output |
|---|---|
| `./scripts/check.sh`, followed by `echo $?` | The output tail reports four passing phases and exit `0`. All 230 discovered tests ran and passed in 0.760 seconds. It reports zero failures, errors, skips, expected failures, unexpected successes and discovery errors. |
| `uv run --no-sync python -m unittest -v tests.runtime.test_short_term_memory`, followed by `echo $?` | All 18 named tests H01–H18 passed in 0.103 seconds. Exit `0`. The test names match the reviewed module. |

The checked-in script names the phases lint, formatting, types and tests. Its type-check configuration sets `failOnWarnings = true`. The supplied excerpt omits the setup and type-check lines and the full-suite test IDs. The count of 230 agrees with the 212 baseline tests plus 18 new tests. An exact comparison of IDs from the executed full suite remains pending.

### Candidate inspection

At handoff and review, the local branch was `main` at `1bb87daf5db51f04dbe413720fbe08025840de4b`, with no staged changes. The unstaged tracked changes were the pre-existing edits to the two `.codex/agents/` TOML files. The Task 07 contract, understanding report and two new Python files were untracked. Tracked source, baseline tests, dependencies and check configuration matched `HEAD`. The two candidate Git blobs matched the handoff. The supplied test output did not include the tested revision, working-tree differences or blob IDs.

| File | Reviewed Git blob |
|---|---|
| `src/moonlight/runtime/short_term_memory.py` | `49f031e9cc2f55e26de6869d9872384da1720d57` |
| `tests/runtime/test_short_term_memory.py` | `b0ac8216ded8f4acb498302dc1053945c8072492` |

Inspection confirmed that recording validates readiness and serializes the public outcome before publishing any changes. Progress updates use the existing evaluator. History stores the canonical public string without retaining the submitted envelope, handler data or grants. Builds delegate to the existing request builder and propagate callback failures without changing memory. The production tool turn continues to use its existing entry point. The coding agent did not run checks.

| Criterion | Evidence and outcome |
|---|---|
| A | Inspection and reported H01–H03, H08–H11 and H18 passes support the bound scope, immutable snapshots, 16-record retention and isolation. |
| B | Inspection and reported H03–H09, H17 and H18 passes support ready-step checks, atomic rejections, both prerequisites for review, no advancement on failures or incomplete successes and plan-ordered progress after eviction. |
| C | Inspection and reported H12–H18 passes support exact request facts and history depth, fresh grants, one full count, budget equality, overflow and callback propagation. |
| D | Inspection and reported H05–H06, H10–H12 and H15–H17 passes support public-only observations and separate authorization, including denial after revocation and a single handler invocation. |
| E | Approval, allowed file scope, local candidate blobs and the names of all focused passes were confirmed. Full regression IDs and the tested checkout identity remain unverified. No Task 07 hosted run was supplied for comparison. |

## 4. Deviations

None.

## 5. Remaining issues

- To finish criterion E, match the local run to the reviewed revision and blobs and compare the full-suite log with the baseline IDs. The full check output can also confirm the setup and warning counts. If Dan triggers a hosted check, record its link, tested checkout SHA and matching candidate files.
- Independent planner review, Dan’s acceptance and separate authorization for the module records remain pending. No implementation defects were reported or identified in inspection. The runtime assumes one writer and relies on the caller to verify completion. A request with zero observations can still exceed the token budget.

## 6. Final status

**BLOCKED**
