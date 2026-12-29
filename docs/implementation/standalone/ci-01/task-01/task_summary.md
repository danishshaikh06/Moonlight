# Moonlight CI-01 understanding report

1. **Task and objective.** Standalone CI-01 creates one repeatable quality check for local WSL and GitHub Actions. It verifies the locked environment, lint, formatting, types and test discovery while preserving existing behavior and test identities.
2. **Observable functionality.** `./scripts/check.sh` verifies the exact uv and managed Python versions, requires a locked dev sync, then runs Ruff lint, Ruff format check, basedpyright and the guarded unittest runner. Setup failure stops immediately. Once setup passes, all four phases run and any failure makes the overall result nonzero. The `Moonlight checks` job invokes the same executable on normal PRs to any base branch and pushes to `main`.
3. **Implementation sequence.** After separate approval, recheck the checkout and obtain Dan’s C01 baseline before configuration changes. Pin CPython 3.11.18, uv 0.14.0, uv_build 0.12.5, Ruff 0.17.8 and basedpyright 1.40.3. Regenerate the lock with pinned `uv lock` without upgrades. Review the lock diff, then add the runner, executable script, workflow and README instructions. Stop for Dan’s initial diagnostic run. Fix only reported lint and type findings and hand back the diff for rerun and separate formatting approval. Once Dan confirms separation, format only the affected paths with configured, installed Ruff. Review and hand off fresh evidence after any edit. [uv locked sync](https://docs.astral.sh/uv/concepts/projects/sync/), [Ruff formatter](https://docs.astral.sh/ruff/formatter/), [basedpyright settings](https://docs.basedpyright.com/latest/configuration/config-files/)
4. **Existing files to modify.** Update `.python-version` for the exact interpreter, `pyproject.toml` for pins and tool settings, `uv.lock` through uv, and `README.md` for local usage. The following exact Python paths are eligible only for findings or formatting differences reported by Dan. Narrow that list after his diagnostic run. The standalone `docs/implementation/standalone/ci-01/checklist.md` is eligible for verified history updates only after report review, acceptance and separate authorization.

   **Production inventory**

   - `src/moonlight/__init__.py`
   - `src/moonlight/agents/agent_registry.py`
   - `src/moonlight/agents/agent_permissions.py`
   - `src/moonlight/protocol/agent_decision.py`
   - `src/moonlight/protocol/decision_json.py`
   - `src/moonlight/protocol/model_request.py`
   - `src/moonlight/runtime/execution_context.py`
   - `src/moonlight/runtime/tool_turn.py`
   - `src/moonlight/tools/schemas.py`
   - `src/moonlight/tools/tool_dispatcher.py`
   - `src/moonlight/tools/tool_registry.py`

   **Test inventory**

   - `tests/agents/test_agent_registry.py`
   - `tests/agents/test_agent_permissions.py`
   - `tests/protocol/test_agent_decision.py`
   - `tests/protocol/test_model_request.py`
   - `tests/runtime/test_execution_context.py`
   - `tests/integration/test_tool_turn.py`
   - `tests/tools/test_create_task_args.py`
   - `tests/tools/test_create_task_args_json_schema.py`
   - `tests/tools/test_tool_dispatcher.py`
   - `tests/tools/test_tool_registry.py`

5. **New files.** Create only `docs/implementation/standalone/ci-01/task-01/task_summary.md` now. After implementation approval, create `scripts/run_tests.py` for guarded discovery, executable `scripts/check.sh` for the checks, and `.github/workflows/ci.yml` for GitHub Actions. Create `docs/implementation/standalone/ci-01/task-01/task_completed_summary.md` for evidence or a concrete blocker. The closeout path is `docs/implementation/standalone/ci-01/checklist_completion_summary.md`, gated by planner review, Dan’s acceptance and separate documentation authorization.
6. **Engineering practices.** Configure Ruff for `py311`, line length 100 and E4, E7, E9, F and I. Use basedpyright standard mode with `failOnWarnings`, Python 3.11, all three source directories and `src` as an extra path. Discover once from `tests` with repository top level and fail on empty, mismatched, failed, errored or skipped suites, expected failures and unexpected successes. Preserve negative fixtures and use narrowly scoped test-only typing adjustments when justified by diagnostics. Keep the workflow on `ubuntu-24.04` with a 15-minute timeout, read-only contents permission, pinned checkout and uv actions, credential persistence and caching disabled, per-PR cancellation and distinct push groups. Record the tested checkout SHA. [Python 3.11 unittest discovery](https://docs.python.org/3.11/library/unittest.html#test-discovery), [uv Actions integration](https://docs.astral.sh/uv/guides/integration/github/)
7. **Exclusions.** No product features, source moves, package marker edits, module record updates, new test suite, fixed discovery floor, additional files, ignored diagnostics, weakened assertions, automatic fixes during verification, deployment, secrets, privileged PR jobs or Git operations by agents. Dan alone runs checks and controls PRs and pushes.
8. **Tests and commands for Dan.** From `/home/danish/projects/Multi-Agent-System/moonlight` in WSL, collect C01 after implementation approval and before tooling changes. Use the existing locked baseline for the original discovery command. The new check requires uv 0.14.0 and access to locked packages.

   ```bash
   git rev-parse HEAD
   git status --short --untracked-files=all
   uv run --locked python -m unittest discover -s tests -t . -p 'test_*.py' -v
   echo $?
   ```

   Use the following for every later local diagnostic, clean run and isolated negative probe.

   ```bash
   ./scripts/check.sh
   echo $?
   ```

   Expect 178 original passing methods across ten modules for C01 and the clean final run, exit `0`, and no failures, errors or skips. C02 checks clean and reused environments. C03–C09 cover setup, lint, format, type errors and warnings, empty or failing discovery, skips and failure aggregation. C10–C12 cover actual PR and main-push evidence and concurrency. C13 compares test identities and the separate change sets. Record tested revisions and fingerprints, actual counts, phase statuses, versions, warnings, sanitized diagnostics and both CI run URLs.
9. **Expected results.** A–E require matching test identities, clean quality phases with the exact locked environment, nonzero results for all prescribed negative probes, reviewable diagnostic and formatting changes, and passing PR and main-push runs with the pinned read-only workflow. Pending main-push evidence keeps completion pending. Dan controls the decision to merge.
10. **Checkout and concerns.** Local `HEAD` and `origin/main` match `64bb4943decb46a80e8df5237d00189273735fc2`. No staged or unstaged tracked changes or nested rulebooks were found. The contract fingerprint matches the approved Revision 1 checklist. The checklist, contract and empty `docs/implementation/standalone/ci-01/checklist_completed_summary.md` are pre-existing untracked files. The empty file’s name differs from the approved closeout path and remains outside this task’s edits. The Python inventory and ten empty package markers are present. Source inspection found 178 methods, with 26 agent, 32 protocol, 86 tool, 16 runtime and 18 integration tests. The previous 178 passes predate reorganization. Tooling files and settings in this contract are absent, and the `uv` on `PATH` reports 0.12.5. The pinned uv must be available before lock regeneration. No conflicting source changes were found. [CPython catalog](https://raw.githubusercontent.com/astral-sh/uv/0.14.0/crates/uv-python-managed/download-metadata.json), [uv 0.14.0 release](https://github.com/astral-sh/uv/releases/tag/0.14.0)
11. **Proposed deviations.** None.

**Awaiting Dan’s approval to implement this task.**
