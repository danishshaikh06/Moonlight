# CI-01 · Continuous integration, linting and formatting

**PROPOSED · Revision 1 · Awaiting Dan’s scope and contract approval**

Standalone repository engineering · One task · 29 December 2026  
Placement: `docs/implementation/standalone/ci-01/task-01/task.md`

## 1. Task overview

Introduce one reproducible quality check for local WSL and GitHub Actions. This assignment sits outside every module. Its directory number is local to CI-01. Module 02 stays at four accepted tasks out of twelve. Do not start Task 05 or change any module records.

Planning baseline is [main at 64bb494](https://github.com/danishshaikh06/Moonlight/tree/64bb4943decb46a80e8df5237d00189273735fc2). Dan approved the reorganization. The reviewed tree contains the new packages and ten test modules. No local checkout state or post-move test run is claimed. Dan must approve this standalone placement and scope before the coding agent begins. Approval of this document authorizes only the understanding stage.

## 2. Objective and purpose

A change can currently reach review without a common check for dependency drift, Python defects, format differences, type errors or lost test discovery. Give every proposed change one repeatable verification command. A successful run must mean the required checks actually ran against the reviewed code.

## 3. Scope of implementation

One Linux job, one Bash entry point, existing unittest discovery, a small test runner with an explicit empty-suite guard, pinned tools, local instructions and focused corrections to diagnosed issues. Keep formatting in a separate reviewable change set. The stages below remain one assignment.

Exclude deployment, publishing, Docker, coverage thresholds, hooks, dependency bots, security scanners, branch protection changes, repository settings, version matrices, new runtime features and module work. No new test framework or separate CI-only test suite.

## 4. What to do

- Run on standard pull requests to any base branch and every push to main. Use the same command locally and in CI, `./scripts/check.sh`.
- Check the pinned environment, lock consistency, Ruff lint, Ruff formatting, basedpyright and the complete existing suite. Report every failed phase and return nonzero if any fails.
- Preserve runtime behavior, intentional negative tests, CLI, imports and all 178 existing test identities. Do not use 178 as a permanent hard-coded threshold.
- Give Dan distinct review points for tooling, diagnostic corrections and formatting. Dan alone handles Git operations, triggers checks and supplies results.

## 5. How to do it

1. **Understand.** Inspect Section 7, local HEAD, applicable instructions, status, staged and unstaged changes, and untracked files. Respect the exclusions in AGENTS.md. Compare against the pinned baseline. Confirm the approved standalone checklist and contract. Stop on conflicting changes, missing approvals or materially different tooling.
2. **Write only task_summary.md.** Use eleven short numbered bullets covering objective, observable behavior, sequence, exact existing paths to modify, exact new paths, practices, exclusions, tests and Dan’s commands, expected results, concerns and proposed deviations. Use “None” where appropriate. End with **Awaiting Dan’s approval to implement this task.** Stop. No installs, formatting, lock changes, code or tests before approval.
3. **Baseline.** After Dan’s separate approval, recheck the checkout. Ask Dan for C01 on the reorganized code before changing configuration. Preserve the discovered IDs. Resolve discrepancies before relying on the baseline.
4. **Tooling change set.** Make the configuration and lock changes in Section 12. Use the approved uv version to regenerate the lock, never hand-edit it. Dependency locking is the only package-management write required of the coding agent. If the pinned tool is unavailable, have Dan provide it. Review the dependency diff before continuing.
5. **Runner and script.** Implement the two files in Section 8 using the exact interfaces in Section 11. Add the workflow and README usage. Stop for Dan’s initial diagnostic run using the single entry point. Record findings by tool, rule, path and line. No speculative edits merely because a file is listed.
6. **Diagnostic change set.** Fix actual lint and type findings in the approved inventory. Keep imports, annotations, narrowing and test fixture corrections reviewable. Dan reruns the entry point. Confirm lint and types are clean, tests pass and any remaining failure is isolated to formatting. Hand Dan the diff for a separate checkpoint before formatting. Dan owns any commits.
7. **Formatting-only change set.** After Dan confirms separation, use installed, configured Ruff via `uv run --no-sync ruff format` with explicit affected paths only. Do not format unrelated files or combine logic changes with this pass. If Ruff is unavailable, Dan provisions the locked environment. Reinspect the diff. Any follow-up semantic correction goes in a separate reviewable change set. Refresh affected evidence after every edit.
8. **Verify and stop.** Hand Dan the final commands and matrix. Do not launch tests, lint, format checks, type checks, CI, scripts or benchmarks. Follow Sections 15 and 18. Never start another assignment.

## 6. What NOT to do

- No auto-fixes in CI or check.sh, unchecked pipelines, continue-on-error, blanket exclusions, rule downgrades, baselines that hide diagnostics, skip markers or new suppression comments.
- Never replace a failing assertion, change production validation to accept bad fixtures, remove negative tests or silence a whole test directory. Do not broaden production types to Any for convenience.
- No second command list in YAML, floating action tags, latest tool versions, unpinned package downloads during checks, write tokens, deployment environments, privileged PR events or self-hosted runners.
- No arbitrary cleanup, source moves, deletions, new root files or changes to prior reports, justfile, rulebooks or module checklists. No branch, staging, commit, push, PR, merge or settings operations by either agent.

## 7. Existing files and components to inspect

Use exact repository-relative paths. Read root AGENTS.md and any applicable nested instructions. Only the root rulebook was present at the reviewed revision. Inspect this task’s approved contract and standalone checklist, plus the following read-only evidence unless Section 8 allows a change.

| Paths | Review purpose |
|---|---|
| `.python-version`, `pyproject.toml`, `uv.lock` | Interpreter, dependency markers, build backend and CLI |
| `.gitignore`, `README.md`, `justfile` | Existing cache exclusions, usage and command conventions. Never invoke the push recipe. |
| `docs/implementation/module-02/checklist.md`, `docs/implementation/module-02/checklist_completion_summary.md` | Confirm accepted baseline and unchanged roadmap |
| `docs/implementation/module-02/task-04/task.md`, `docs/implementation/module-02/task-04/task_completed_summary.md` | Historical 178-test evidence and behavior constraints. Earlier paths predate the move. |
| All paths in the Section 8 Python inventory and existing package markers | Imports, Pydantic models, callbacks, negative tests, CLI and discovery |
| `.github/workflows/ci.yml`, `scripts/check.sh`, `scripts/run_tests.py` | Absent on reviewed main. Check for local additions before creating anything. |

## 8. Files expected to be created or modified

Root is Dan’s existing Moonlight checkout, previously reported at `/home/danish/projects/Multi-Agent-System/moonlight`. Verify locally. Reuse `docs/implementation/`. **NEW FOLDER** `standalone/` beneath it separates non-module engineering. **NEW FOLDER** `ci-01/` holds this one-item checklist. **NEW FOLDER** `task-01/` holds only this assignment’s three records. Dan creates these documentation directories when placing approved planning files. No empty placeholders.

**NEW FOLDER** `.github/` contains repository automation metadata. **NEW FOLDER** `.github/workflows/` contains Actions workflows. **NEW FOLDER** `scripts/` contains executable developer commands. It is outside the Python package and needs no initializer. The coding agent creates these only after implementation approval as each file is needed.

| Order and owner | Exact path | Folder and action | Responsibility, consumer and verification |
|---|---|---|---|
| 0 · Planner supplies, Dan places | `docs/implementation/standalone/ci-01/checklist.md` | New · create after scope approval | Approved one-item baseline, decisions and evidence. Both agents inspect. Later updates require Section 18. |
| 0 · Planner supplies, Dan places | `docs/implementation/standalone/ci-01/task-01/task.md` | New · place this file | Contract for coding agent. Dan reviews against the proposal. |
| 1 · Coding agent | `docs/implementation/standalone/ci-01/task-01/task_summary.md` | New task folder, already placed · create | Understanding and exact planned paths. Review and explicit approval before code. |
| 2 · Coding agent | `.python-version` | Existing root · modify | Exact interpreter for uv and script. C02–C03. |
| 2 · Coding agent | `pyproject.toml` | Existing root · modify | Version constraints, dev tools, Ruff and basedpyright settings. C02–C06. |
| 3 · Coding agent | `uv.lock` | Existing root · regenerate | uv resolves dependencies for locked sync. Inspect diff. C02–C03. |
| 4 · Coding agent | `scripts/run_tests.py` | New · create | main() discovers and runs unittest once. Invoked by check.sh. C02, C07–C09. |
| 5 · Coding agent | `scripts/check.sh` | New · create executable | Single entry point for Dan and Actions. Coordinates uv and every check. C02–C12. |
| 6 · Coding agent | `.github/workflows/ci.yml` | New · create | Triggers, restricted setup and script call. C10–C12. |
| 7 · Coding agent | `README.md` | Existing root · modify | Local prerequisites, command, failure semantics and formatting procedure. Dan follows it for C02. |
| 8–9 · Coding agent | Python inventory below | Existing folders · conditional edits only | Diagnostic fixes then isolated formatting. C01–C09, C13. |
| 10 · Coding agent | `docs/implementation/standalone/ci-01/task-01/task_completed_summary.md` | Existing by this stage · create | Evidence or blocker report for independent review. Section 18. |
| 11 · Coding agent | `docs/implementation/standalone/ci-01/checklist_completion_summary.md` | Existing by this stage · create after authorization | One-task closeout alongside authorized checklist.md update. Planner reviews. |

### Conditional Python inventory

Every path below exists. Apply only documented fixes in stages 8–9 of the placement table. Preserve each listed interface. Record the exact selected paths in the understanding report, then narrow against Dan’s diagnostics. If a new path is required, stop and request approval. No deletions.

| Production path | Responsibility and dependency | Matching test path and consumer |
|---|---|---|
| `src/moonlight/__init__.py` | main, CLI entry point | `tests/tools/test_create_task_args.py` checks CLI and silent imports |
| `src/moonlight/agents/agent_registry.py` | AgentDefinition and resolve_agent supply identity to policy and runtime | `tests/agents/test_agent_registry.py` |
| `src/moonlight/agents/agent_permissions.py` | get_effective_permissions combines registry and tool grants for runtime | `tests/agents/test_agent_permissions.py` |
| `src/moonlight/protocol/agent_decision.py` | Tagged models, parse_agent_decision and schema use shared JSON decoding | `tests/protocol/test_agent_decision.py` |
| `src/moonlight/protocol/decision_json.py` | decode_decision_object serves both decision consumers | `tests/protocol/test_agent_decision.py`, `tests/integration/test_tool_turn.py` |
| `src/moonlight/protocol/model_request.py` | AgentContext, build_model_request and validate_token_budget feed runtime | `tests/protocol/test_model_request.py` |
| `src/moonlight/runtime/execution_context.py` | AgentExecutionContext binds policy and turn | `tests/runtime/test_execution_context.py` |
| `src/moonlight/runtime/tool_turn.py` | run_tool_turn connects requests, decoder and dispatcher | `tests/integration/test_tool_turn.py` |
| `src/moonlight/tools/schemas.py` | CreateTaskArgs and schema export feed registry | `tests/tools/test_create_task_args.py`, `tests/tools/test_create_task_args_json_schema.py` |
| `src/moonlight/tools/tool_dispatcher.py` | Dispatch and serialization use registered schemas and grants | `tests/tools/test_tool_dispatcher.py` |
| `src/moonlight/tools/tool_registry.py` | ToolSpec, TOOL_REGISTRY and permission checks serve requests and dispatch | `tests/tools/test_tool_registry.py` |

Each matching test file exercises its named component and is consumed by unittest discovery. All ten empty package markers are checked but remain read-only. No other path is permitted.

## 9. Architectural requirements

Use a single Linux job with a stable job name, **Moonlight checks**. The workflow installs the pinned uv executable and invokes the same script as Dan. The script owns environment setup and sequencing. A small standard-library runner owns test discovery and outcomes. This avoids parsing human-readable logs or maintaining two versions of the checks.

**Warning policy — fail the build on basedpyright warnings.** Use standard mode and explicit failOnWarnings. On this small codebase a visible warning should be resolved while the change is under review. A nonblocking stream makes new warnings difficult to distinguish from existing debt. Standard mode limits initial churn. Do not switch to strict or all in this task. Unexpected diagnostic volume requires a discussion with Dan before any relaxation.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity** — Use Bash and the standard unittest library. Keep the script short and the runner focused. No duplicate shell functions, abstractions or wrappers without a clear responsibility.
- **Architecture** — Keep CI orchestration outside product code. No imports from scripts or tests in src. Use existing package boundaries and settings in pyproject.toml.
- **Quality** — Meaningful names, typed Python functions, explicit failure handling, quoted shell arguments and useful phase labels. Remove unused code. Comment only non-obvious decisions.
- **Maintainability** — Keep pins reviewable. Document a single local command. Avoid new configuration files and speculative dependencies. Preserve the existing CLI and API.
- **Security** — Validate inputs and treat PR code as untrusted. Never expose credentials or evaluate event text as shell code. Use least privilege and avoid privileged execution.
- **Testing** — Exercise real check failures. Preserve negative fixtures and assertion strength. Avoid mocks that replace the behavior under review.
- **Change management** — Inspect before editing, protect local work and review all changed and untracked files. Keep mechanical formatting separate. Explain deviations and obtain approval before expanding scope.

## 11. Required inputs and outputs

### Workflow

Use `pull_request` with no base-branch or path filter and `push` restricted to `main`. One job on `ubuntu-24.04`, 15-minute timeout. Cancel superseded PR runs by PR number. Give push runs distinct groups so each main push remains observable. Use standard PR merge checkout. Record the tested checkout SHA, which may differ from the PR head. No matrix or deployment.

### scripts/check.sh

Executable Bash with LF endings. Resolve and enter the repository root from the script path, independent of caller directory. Accept no arguments. Check the uv version, select the exact managed Python from .python-version, install that interpreter via uv if needed and verify the resolved interpreter version. Require `uv sync --locked --group dev` before invoking tools. Use the pinned interpreter explicitly and fail on incompatible overrides. Do not reuse an unrelated active environment.

After successful setup, use the project environment with `uv run --no-sync` for these phases in order.

| Phase | Command following the uv prefix |
|---|---|
| Lint | `ruff check src tests scripts` |
| Formatting | `ruff format --check src tests scripts` |
| Types | `basedpyright` |
| Tests | `python scripts/run_tests.py` |

Environment failure stops immediately. Once ready, run all four phases to expose the complete diagnostic baseline. Preserve each status even when earlier phases fail. Print the tool versions, phase names, individual outcomes and final summary. Return 0 only if all required phases passed. Propagate interruption and fail on missing commands. Never rewrite source, settings or the lockfile during verification. Managed interpreter, environment and cache writes are expected.

### scripts/run_tests.py

Use a typed main returning an integer and propagate it as the process exit code. Resolve root from the script, discover with start directory tests, pattern test_*.py and explicit top level repository root. Use one TestLoader and one discovered suite. Call countTestCases before running. Reject zero with a clear diagnostic. Run the same suite once with verbose TextTestRunner. Report discovered, run, failed, errored and skipped counts. Fail on discovery/import errors, zero executed tests, discovered/executed mismatch, any failure, unexpected success, expected failure or skip. The present suite requires none of those exceptions. No permanent numeric test-count floor. No fallback discovery path. Runner diagnostics must avoid secrets and raw environment dumps.

## 12. Dependencies and integration requirements

These are proposed exact pins, verified against upstream releases and action manifests during planning. End-to-end installation remains for Dan to confirm.

| Component | Required pin and placement |
|---|---|
| CPython | [3.11.18 in uv’s Linux catalog](https://github.com/astral-sh/uv/blob/0.14.0/crates/uv-python-managed/download-metadata.json) in .python-version. Preserve project requires-python >=3.11. |
| uv | [0.14.0](https://github.com/astral-sh/uv/releases/tag/0.14.0) in tool.uv.required-version as an exact equality and in setup-uv’s version input. Document the same local prerequisite. |
| Build backend | [uv_build 0.12.5](https://github.com/astral-sh/uv/releases/tag/0.12.5) exact in build-system.requires, within the existing range. Preserve backend and moonlight:main. |
| Ruff | [0.17.8](https://github.com/astral-sh/ruff/releases/tag/0.17.8) exact in dependency-groups.dev |
| basedpyright | [1.40.3](https://github.com/DetachHead/basedpyright/releases/tag/v1.40.3) exact in dependency-groups.dev |
| Checkout | [actions/checkout v7.0.1](https://github.com/actions/checkout/commit/3d3c42e5aac5ba805825da76410c181273ba90b1) at `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| uv setup | [astral-sh/setup-uv v10.4.2](https://github.com/astral-sh/setup-uv/commit/36300bab3f61b84e19f32b6bd26b7897f3c7e951) at `36300bab3f61b84e19f32b6bd26b7897f3c7e951` |

Keep existing runtime requirements and rely on the committed resolver lock for exact runtime and transitive versions. Current 3.11 resolution includes NumPy 2.4.6, Pydantic 2.14.4 and pydantic-core 2.50.5. Preserve the alternate NumPy marker for newer interpreters. Run only the approved dependency operation `uv lock` without upgrade flags during implementation. Investigate unrelated churn, platform conflicts and interpreter availability with Dan before changing pins.

Configure Ruff in pyproject.toml with py311 target, line length 100 and initial lint selection E4, E7, E9, F and I. Preserve default safe formatting conventions. Configure basedpyright in the same file with typeCheckingMode standard, failOnWarnings true, pythonVersion 3.11, include src, tests and scripts, and extraPaths containing src. Use the synchronized environment. No global ignores, baselines, excluded test trees or external type-checker actions.

No database, migrations, credentials, artifact upload or production integration. Dan owns rollback of the workflow, scripts, pins, lock and associated changes as a coherent set. Preserve evidence and unrelated work.

References: [uv locked sync](https://docs.astral.sh/uv/concepts/projects/sync/), [uv Actions integration](https://docs.astral.sh/uv/guides/integration/github/), [Ruff formatter](https://docs.astral.sh/ruff/formatter/), [basedpyright settings](https://docs.basedpyright.com/latest/configuration/config-files/), [unittest discovery](https://docs.python.org/3.11/library/unittest.html#test-discovery).

## 13. Error handling requirements

- Missing uv, a wrong version, incompatible Python, stale lock or failed dependency installation must produce a clear setup failure. No automatic lock repair. Missing verification evidence blocks sign-off.
- Preserve meaningful tool diagnostics. Never let a later successful test erase an earlier failure. Do not retry a failure silently. No success on cancellation, missing output or skipped required jobs.
- Distinguish setup errors from source defects and intentionally injected negative cases. For an ordinary failed run, report the affected rule, path, cause and smallest correction to Dan. Rerun after changes. Do not infer a clean result from inspection.
- Existing tests deliberately mutate frozen fields and pass incorrect input types. Preserve their runtime calls and exceptions. Prefer precise annotations and narrowing. Where a test deliberately violates a static contract, isolate that exact bad value at its boundary using a narrowly justified test-only cast or dynamic operation. No blanket Any, suppression comments or production bypasses. Escalate genuine behavioral defects for separate approval.

## 14. Security requirements

Set workflow permissions to contents read only. Leave all other scopes disabled. Disable checkout credential persistence and setup-uv caching for this first rollout. Use only the two verified action SHAs above, with release comments. No custom secrets, PATs, SSH keys, OIDC, write access or credential forwarding to project commands. The ephemeral GitHub token used by Actions for read-only setup must never be passed to the script. No pull_request_target, PR-controlled shell interpolation, privileged runner, cross-run artifacts or deployment step.

Use GitHub-hosted ephemeral runners. Run locally only on code Dan trusts. Respect [GitHub Actions secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use). No agent may trigger CI or alter branch protection. A failing check reports failure. Merge enforcement requires separate repository settings outside this task.

## 15. Testing instructions

**Dan alone executes checks.** The coding agent writes the runner and supplies the following instructions. No new product test framework. Use Bash in the verified WSL checkout with uv 0.14.0, access to the locked package sources, and the approved revision. Dan controls every push and PR. Negative probes are Dan-only, temporary and isolated from the clean review snapshot. Never commit probes or publish intentionally broken code.

### Commands for Dan

Before implementation, from the repository root, capture the current SHA, status and original test output.

```bash
git rev-parse HEAD
git status --short --untracked-files=all
uv run --locked python -m unittest discover -s tests -t . -p 'test_*.py' -v
echo $?
```

Once tooling exists, the sole verification command in the repository root is

```bash
./scripts/check.sh
echo $?
```

Use the same command for every local probe and clean rerun. For negative probes use a disposable copy controlled by Dan with no credentials, Git metadata or copied virtual environment. Change only the stated condition per probe. Start each case from clean inputs. Record the failing phase and status. Do not weaken the actual project settings or test suite. Test IDs below identify manual acceptance scenarios, not additional unittest methods.

| ID · criterion | Setup and action | Expected result |
|---|---|---|
| C01 · A | Dan runs the original discovery command on the reorganized baseline and saves the verbose IDs. | 178 passed across ten modules, zero errors, failures and skips, exit 0. If different, reconcile before fixes. |
| C02 · A,B | Run the new command in a clean environment, then repeat with the existing environment. Inspect version output and tracked diff. | Identical pins and checks, all four phases green, original test IDs retained, exit 0. No source or lock rewrite. |
| C03 · B | In separate copies use a conflicting uv version, remove the lock, then change a direct dependency pin without refreshing the lock. | Each case fails setup without rewriting the lock or reporting later checks as passed. |
| C04 · C | Add an unused import to a temporary copy of a Python file. Run the command. | Ruff reports F401 and nonzero overall status. The script leaves the import intact. |
| C05 · C | In a copy introduce valid, unformatted spacing in a Python assignment that otherwise passes lint. | Formatting check fails and prints the file. No automatic rewrite. |
| C06 · C | In separate copies introduce an incompatible annotated assignment, then a warning-only diagnostic. For the latter use a temporary probe with an unused import and set reportUnusedImport to warning in the copy only. Inspect the basedpyright phase independently of Ruff. | Type error blocks. Warning-only basedpyright output shows zero type errors, at least one warning and nonzero type-check status. No permanent settings change. |
| C07 · D | In a disposable copy retain tests and package markers but exclude every test_*.py from that copy. | Discovery reports zero and the test phase fails explicitly. No false success. |
| C08 · D | In separate copies introduce one failing assertion, one import error, then one skipped test. | Each produces a nonzero test phase and process exit. Output distinguishes the reason. |
| C09 · D | Combine a lint failure with an otherwise passing suite. Remove the probe by returning to a clean copy and rerun. | The first run shows a failed lint phase and successful tests but exits nonzero. Clean run passes. |
| C10 · E | Dan opens or updates a normal PR containing the reviewed changes. Inspect workflow logs, trigger, permissions, SHA and setup. | One required job invokes the same executable, matches pins, reports the full suite and passes. No secrets or write scopes. |
| C11 · E | When Dan independently authorizes a push or merge to main, inspect the resulting run and compare its exact SHA with the pushed revision. | Main push triggers the same job and passes. No deployment. A pending push is pending evidence, never permission to merge. |
| C12 · E | Inspect workflow event filters and concurrency. If Dan updates the same PR during a run, check the newer run and prior status. | No privileged event or extra action. Only obsolete runs for that PR may be cancelled. The latest reviewed run must pass. Concurrency is inspection-only if no overlapping run occurs. |
| C13 · A,C | Compare tooling, diagnostic and formatting changes separately. Compare C01 and final verbose method IDs and counts. | Formatting changes contain no behavior edits. No missing tests, weakened assertions, skipped cases or unrelated dependency drift. |

Expected method counts by area are agents 26, protocol 32, tools 86, runtime 16 and integration 18. Total 178. Inspect current source if counts diverge. Never edit discovery to force the expected result. No live application, DB, authentication or performance benchmark is required. The workflow timeout bounds runaway execution.

Collect actual discovered, executed, passed, failed, error and skip counts, warnings by phase, exit statuses, sanitized diagnostics, installed versions, workflow URLs and tested SHAs. Record local changed-file fingerprints when HEAD alone is insufficient. Distinguish expected failures from actual clean-run failures. Reject stale evidence. After the handoff say **Awaiting Dan’s test results** and stop.

## 16. Expected results and gains

Dan and reviewers see the same checks for the same revision. Dependency drift, formatting differences, supported lint rules, type diagnostics and empty test discovery become visible failures. Existing model/tool behavior stays intact. This improves review reliability without granting deployment or merge authority.

## 17. Acceptance criteria

| ID | Pass condition | Evidence |
|---|---|---|
| A | Current test identities and behavior preserved. Separate change sets available. | C01, C02, C13 and manual diff review |
| B | Pinned installation and stale-lock rejection work locally and in CI. | C02–C03, C10–C11 |
| C | Lint, formatting, type errors and warnings fail correctly. Final clean run has zero violations. | C04–C06, C09, C13 |
| D | No success on zero discovery, skipped or failing tests, or masked phase failures. | C07–C09 and clean C02 |
| E | Both triggers use the same entry point with read-only permissions and verified SHAs. | C10–C12, workflow inspection and matching run evidence |

Both actual positive event runs are required for final completion. If the PR is green and a main push has yet to occur, give Dan the interim evidence and leave final acceptance pending. Dan alone decides whether and when to merge. Do not demand an accepted completion report as a precondition for obtaining the main-push evidence.

## 18. Completion checklist

- [ ] Confirm Dan approved the standalone scope, contract and latest understanding report at their respective gates. No module task was added or advanced.
- [ ] Inspect tracked, staged and untracked changes. Record the approved paths, dependency diff, tools and isolated formatting review. Reconcile all prior tests and review the final executable mode.
- [ ] Verify A–E using current evidence from Dan. Separately label static inspection, historical reports and executed results. Missing, cancelled or skipped required checks preclude both completion statuses.
- [ ] First create `docs/implementation/standalone/ci-01/task-01/task_completed_summary.md` after reviewing evidence or identifying a concrete blocker. Include objective, approach, delivery, all file actions and purposes, exact revision or fingerprints, commands, results, counts, exits, warnings, CI links, negative cases, security, regressions, deviations with rationale and approvals, remaining issues, limitations, unverified paths and debt.
- [ ] Choose exactly one status. COMPLETED requires all mandatory evidence. COMPLETED WITH KNOWN ISSUES permits only documented nonblocking issues with mandatory criteria verified. BLOCKED covers missing required evidence or prerequisites. FAILED covers confirmed required failures on the clean candidate. Preserve prior reports and corrections.
- [ ] Request Dan’s separate authorization for the two standalone records as a pending decision after independent review and acceptance. Stop at report handoff. Do not edit records while waiting.
- [ ] Only after the planner reviews the report, Dan explicitly accepts CI-01 and Dan authorizes documentation, the coding agent updates `docs/implementation/standalone/ci-01/checklist.md` and creates or updates `docs/implementation/standalone/ci-01/checklist_completion_summary.md`. The checklist maintains the baseline and approval history. The summary covers revision, objective, the single task, files, integrated demonstration, test and regression evidence, approvals, limitations, risks and final status.
- [ ] Preserve all earlier decisions. If records are missing, recover requirements from this completion checklist and reconcile the report and approval evidence. Ask Dan about gaps. This standalone checklist has no earlier task. Never reconstruct or modify module history here.
- [ ] Stop after documentation. Planner reviews closeout. No deployment, module work or new assignment follows automatically.

## 19. Known constraints and assumptions

The standalone location and document ownership require Dan’s approval as an exception to module-numbered placement. No rulebook edits are part of CI-01. The inspected main revision contains no CI workflow, check script, Ruff configuration or basedpyright settings. The 178 methods were identified by source inspection and previous reports. The post-reorganization run, current diagnostic counts, clean installation and CI outcomes remain unverified.

Local WSL and GitHub-hosted Linux are the target environments. Exact action references were resolved at planning time. Confirm upstream identities before implementation and pause on any mismatch or unavailable pin. Reproducibility covers the declared interpreter and dependency set. Hosted runner images and external service availability remain outside that guarantee. Changing the warning policy, disabling a check, adding a new path or introducing behavior changes requires Dan’s explicit decision.

