# Moonlight · CI-01 · Checklist completion summary

**Dan accepted the task and authorized this documentation update.**

## Task and reviewed revision

Standalone CI-01 provides a reproducible quality check for local WSL and GitHub Actions through `./scripts/check.sh`. The reviewed revision is `9f28c196e01ca1cafaf399e6d6c92b8b5431d83e`. Git records the script as executable (`100755`) at that revision.

The task created `.github/workflows/ci.yml`, `scripts/check.sh` and `scripts/run_tests.py`. It updated `.python-version`, `pyproject.toml`, `uv.lock` and `README.md`, corrected the diagnosed Python imports and typing, and formatted the seven files reported by Ruff. The [task verification report](task-01/task_completed_summary.md) lists the source and test paths and records the separate reviews.

## Verification and regression evidence

| Evidence | Result |
|---|---|
| C01 and C13 | The 178 original test IDs were retained. The formatting diff was reviewed separately. |
| C02–C09 | All 15 cases passed in disposable copies. Clean, reused and recovery runs exited `0`. The expected failures exited `1`, including the warning-only type check, empty discovery, assertion failure, import error and skip. |
| C11 | One `Moonlight checks` job passed on the `main` push. It recorded the reviewed SHA, ran `./scripts/check.sh` with read-only contents permission and passed all 178 tests with zero failures, errors or skips. |
| C12 | Workflow inspection confirmed the standard PR trigger, `main` push filter, PR cancellation by PR number and separate push groups. |
| C10 | A passing standard pull-request run and its tested checkout SHA are pending. |

The clean local and hosted runs used uv 0.14.0, Python 3.11.18, Ruff 0.17.8 and basedpyright 1.40.3. The local probe logs are available at `/tmp/moonlight-ci01.Plq5tNHA/logs`. [Main push workflow run](https://github.com/danishshaikh06/Moonlight/actions/runs/52539940419)

## Approvals and remaining verification

Dan approved the standalone scope, the implementation, the separate formatting pass, acceptance of CI-01 and these two documentation updates. The PR trigger has been reviewed in the workflow. This record does not authorize a subsequent assignment.
