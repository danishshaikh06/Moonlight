# M02-FIX-01 · Module 02 planning and accounting checks

**LOCKED · Checklist revision 1 · One standalone task · Approved by Dan on 1 January 2027**

**Task 01 status · COMPLETED · Accepted by Dan**

On 1 January 2027 Dan withdrew approval of the F1-only draft and requested all three [Module 02 findings](../../module-02/known-issues.md) in one task. The withdrawal applied to revision 1 of the [Task 01 contract](task-01/task.md). The locked Module 02 checklist records 12 accepted tasks.

## Objective and baseline

Make the offline authentication demonstration detect a missing dependency, reject incorrect reservation totals and enforce its responder’s declared output allowance. Dan can then assess the plan and accounting from the same run before relying on them in later workflows.

The planning baseline was local `main` at `8059586e6b38720303c87c9dca8624e978a349c3`. The [verification report](../../module-02/verification_report.md) identified the three open findings after Task 12. The [completion record](../../module-02/checklist_completion_summary.md) reports the baseline of 303 passing tests and 19 demonstration scenarios.

## Ordered checklist

| Task ID | Title | What it delivers | Builds on | How Dan verifies it |
|---|---|---|---|---|
| M02-FIX-01 / Task 01 | Verify the plan, reconcile reservations and bound offline replies | One change covering F1, F2 and F3, with one review and acceptance decision | Tasks 05–06 plan parsing and readiness, 09 reservations, 10–11 responder and failure handling, 12 demonstration | Run the focused suite, both example commands and full checks. Require all three conditions below |

## Acceptance conditions for Task 01

| Finding | Required change | Observable evidence |
|---|---|---|
| **F1 · Medium** | Parse the actual success reply using `parse_execution_plan`. Compare the complete graph against independent test literals. Design has no prerequisites. API and UI each require design. Review requires both API and UI. | The integration assertion catches either missing review prerequisite even when the completion order stays unchanged. Expectations never read `_PLAN`. Preserve T12-01 and D04. |
| **F2 · Low** | Retain numeric input counts for admitted model requests separately from the public rows, scoped to one run and scenario. Before printing, independently recompute both totals for every row using the fixture rates. Exclude denied requests. | Extend T12-09 to raise both success totals by one while preserving their difference. Require exit 1, empty stdout and only `Demonstration failed.` on stderr. Unchanged rows pass. Include zero admissions and a counted but denied request. |
| **F3 · Medium** | Document on `run_agent_loop` that the application binds the responder to the run’s output allowance and that snapshots report reservations. Apply the configured limit to every checkpoint and demonstration reply using the fixture’s existing character-count proxy. | Exercise the actual offline responder boundary with valid replies exactly at the allowance and one unit over. Exact fit passes. Excess fails before the loop consumes the reply, with `failed/model_failed`, retained admission charges, no subsequent dispatch or retry and no leaked reply. |

For F2, let `I` be the sum of admitted input counts and `R` the sum of their configured output allowances. Expected tokens equal `I + R` and expected cost units equal `I + 2R`. Compare both with the final row independently. Retain the existing budget reconciliation. Never infer expected totals from the row, hard-code historical totals or expose raw requests in output.

For F3, the offline check bounds the text returned by the fixture. A live adapter must enforce the provider’s generation cap using the correct token units. The current callback returns text without trusted usage data. This task cannot establish live generation limits or actual billing.

## Scope and impact

Reuse existing folders and interfaces. The approved scope limits implementation to the following files once Dan separately authorizes implementation.

| File | Responsibility |
|---|---|
| `examples/module_02_agent.py` | Keep admitted counts through final validation and guard both offline responders. Preserve the public JSON, scenario order, command names and exit behavior. |
| `src/moonlight/runtime/agent_loop.py` | Document responder obligations on the existing interface. Preserve callback signatures and runtime behavior. |
| `tests/integration/test_module_02_agent.py` | Add independent graph and output boundary coverage. Extend T12-09 at the final report boundary without bypassing validation. |

The added work beyond F1 is confined to carrying numeric evidence through report generation, checking fixture replies and testing both paths. Guard against mixing scenarios, charging denied calls or confusing character counts with provider tokens. No new dependencies, provider calls, budget policy changes, CI changes, module record edits or deployment. The demonstration still creates planning records in memory. Feature implementation and independent software verification remain outside its scope.

## Verification and decision history

Dan runs the following from the repository root with uv 0.14.0. The first command prepares the locked environment. Record the tested revision and diff, exits, counts, warnings and sanitized failures.

```bash
./scripts/check.sh
uv run --no-sync python -m unittest -v tests.integration.test_module_02_agent
uv run --no-sync python examples/module_02_agent.py checkpoint
uv run --no-sync python examples/module_02_agent.py demonstrate
```

Expect exit 0 for each command, all four check phases passing, all 303 baseline tests retained, new coverage passing and no skips. The checkpoint retains two verified records, four model calls, two handler calls and six admissions. The demonstration retains all 19 rows, including four verified success writes. Negative cases run within the tests.

1. On 1 January 2027 Dan approved checklist revision 1 with F1, F2 and F3 together in Task 01. This locks the scope only. Contract approval and implementation approval remain pending.
2. On Dan’s request, the planner revises `task-01/task.md` for all three findings. Dan reviews that revision before the coding agent prepares `task-01/task_summary.md` and stops for separate implementation approval.
3. After implementation and Dan’s verification, the coding agent writes `task-01/task_completed_summary.md` and stops for independent review and Dan’s acceptance.
4. Only after Dan separately authorizes documentation may the coding agent update this checklist and prepare `checklist_completion_summary.md`. Preserve prior decisions and record evidence for each finding. Dan controls issue status and progression.
5. Dan approved contract revision 2 for the combined scope, then separately approved implementation against the [understanding report](task-01/task_summary.md).
6. The [completion report](task-01/task_completed_summary.md) recorded **COMPLETED** at `eefb127b61ad2852a4c465946facfb149592112f`. F1 verified the exact prerequisite graph. F2 and T12-09 verified the reservation totals for all 19 scenarios and rejection of corrupted evidence before output. F3 verified the exact-fit and overflow outcomes with both model reservations retained. Dan’s full check and focused suite passed 306 and 14 tests, respectively. Both commands exited `0`. PR #14 passed all four phases and retained all 303 baseline test IDs. [PR #14 checks](https://github.com/danishshaikh06/Moonlight/actions/runs/53125869327/job/164511272527?pr=14)
7. Planner review. Dan confirmed that the planner reviewed Task 01 and recommended acceptance.
8. Dan’s acceptance. Dan explicitly accepted Task 01.
9. Documentation authorization. Dan authorized updates to this checklist and the [checklist completion summary](checklist_completion_summary.md).
