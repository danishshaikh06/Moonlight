# Moonlight · CI-01 · Standalone engineering checklist

**LOCKED · Revision 1 · One task · Accepted by Dan · Verification pending**

On 29 December 2026 Dan approved the standalone scope, placement and [CI-01 contract](task-01/task.md) in the reply immediately following delivery of revision 1. This decision supersedes the proposal label on the original contract. The approved file’s Git blob fingerprint is `9bec979ab082add5677418d7aec7023f1c480ab0`. The approved stage is understanding only.

## Scope and baseline

[Reviewed main revision 64bb494](https://github.com/danishshaikh06/Moonlight/tree/64bb4943decb46a80e8df5237d00189273735fc2) contains the reorganized Python packages, uv project and 178 test methods. Dan supplies fresh execution evidence. This checklist is independent of every module. Module 02 remains at four accepted tasks out of twelve.

| ID | Assignment | Outcome | Verification |
|---|---|---|---|
| CI-01 | Continuous integration, linting and formatting | One local and GitHub Actions entry point, pinned environment, strict quality checks and guarded unittest discovery | Dan runs the contract’s C01–C13 scenarios and supplies evidence for criteria A–E. |

## Completion requirements

- [x] A · Preserve existing test identities and behavior. Review tooling, diagnostic fixes and formatting separately.
- [x] B · Pin Python, uv, build tooling and development dependencies. Confirm locked installation and rejection of a stale lock. Local checks and the main push run passed. The pull-request run is pending.
- [x] C · Require Ruff lint and format checks and basedpyright standard mode with warnings treated as failures.
- [x] D · Verify zero discovery, failed tests, unexpected skips and failed phases produce a nonzero result.
- [x] E · Verify read-only, SHA-pinned GitHub Actions runs for a PR and a main push using the same `./scripts/check.sh` as Dan. No custom secrets or deployment.

## Approval and evidence history

1. Dan approved revision 1. Dan places this checklist and the original contract in the standalone directory. No repository edits by the planner.
2. The coding agent reads the approved contract and applicable rules, inspects the checkout and creates only `task-01/task_summary.md`. Stop for Dan’s explicit implementation approval.
3. After separate approval, implement only CI-01. Dan controls Git operations and all check execution. Follow the contract’s review points and retain matching evidence.
4. The coding agent creates `task-01/task_completed_summary.md` after reviewing evidence or documenting a concrete blocker. Stop for independent review and Dan’s decision.
5. Only after planner review, Dan’s acceptance and Dan’s explicit documentation authorization may the coding agent update this checklist and create or update `checklist_completion_summary.md`. Preserve prior decisions. The planner reviews closeout.
6. Dan accepted CI-01 and explicitly directed the coding agent to update the two checklist records with the available evidence. All 15 C02–C09 runs and the [main push workflow](https://github.com/danishshaikh06/Moonlight/actions/runs/52539940419) passed at `9f28c196e01ca1cafaf399e6d6c92b8b5431d83e`. The [closeout summary](checklist_completion_summary.md) records the pending C10 evidence and independent planner review.

Changes to the locked scope require Dan’s approval. No automatic progression, module record updates, branch protection changes or deployment.
