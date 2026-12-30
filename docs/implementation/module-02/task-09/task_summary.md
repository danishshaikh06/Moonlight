# Moonlight Module 02 Task 09 — Understanding report

## 1. Task ID and objective

Module 02, Task 09, contract revision 1. Give each trusted execution a cumulative budget that the caller checks immediately before each model invocation or tool dispatch attempt.

## 2. Observable functionality

`ExecutionBudget` exposes immutable usage snapshots and admits or denies attempts based on elapsed duration, steps, reserved tokens, estimated cost, and consecutive identical tool calls. Each admission charges one step. A model admission also reserves the complete request's input count plus the run's full output allowance and charges both at their configured integer rates. Exact fits succeed, the first denial is permanent, and admitted charges survive downstream failures and memory eviction.

## 3. Implementation approach and sequence

After approval, define `BudgetLimits`, `StopReason`, `BudgetSnapshot`, and `ExecutionBudget`. Validate exact types and ranges in contract order and capture the initial clock reading. Prepare each active attempt before sampling once, then check duration, steps, tokens, cost, and repetition in that order. Commit charges and the clock reading on admission or latch only the reason on denial. Compare tool identities using one private SHA-256 digest of the specified canonical JSON, preserving the streak across model admissions. Add the offline tests and review both new Python files against the contract.

## 4. Existing files to modify

None during implementation. After review, acceptance, and separate documentation authorization, `docs/implementation/module-02/checklist.md` will record the task outcome and `docs/implementation/module-02/checklist_completion_summary.md` will record the supporting evidence, limitations, and approval. Append to `docs/failure-log.md` only if it exists at reporting time and a failure qualifies under AGENTS.md §12.

## 5. New files to create

- `docs/implementation/module-02/task-09/task_summary.md` records this understanding and the file plan.
- `src/moonlight/runtime/execution_budget.py` defines the budget API and admission logic after implementation approval.
- `tests/runtime/test_execution_budget.py` exercises the budget and its use with existing runtime boundaries after implementation approval.
- `docs/implementation/module-02/task-09/task_completed_summary.md` records the candidate review and Dan's verification evidence, or a concrete blocker, at the reporting stage.
- `docs/failure-log.md` is created only if it is absent at reporting time and a failure qualifies under AGENTS.md §12.

## 6. Engineering practices

Use exact integer validation, fixed diagnostics, a monotonic nanosecond clock, and a single shared admission order. Keep state private to one sequential, non-reentrant caller and retain only the output reserve, configuration, counters, clock state, stop reason, and one digest. Use the existing execution context, request builder, parser, and dispatcher in the test integration. Keep fresh grants, tool visibility, argument validation, and completion verification independent of budget admission. The existing Python 3.11.18 and uv 0.14.0 pins and the locked Pydantic 2.14.4, Ruff 0.17.8, and basedpyright 1.40.3 versions match the contract.

## 7. Exclusions and mistakes to avoid

Production loop wiring, terminal outcomes, retries, refunds, cancellation control, persistence, live services, and dependency changes are outside scope. The request counter runs before window validation, so capture its result once and admit the model only after the builder returns successfully. Preserve the original tool offer before calling the responder and use current grants at dispatch. Keep proposal contents, digests, and bound context out of public diagnostics and representations.

## 8. Tests, commands, and expected outcomes

Write exactly 18 discoverable unittest methods. B01–B04 cover strict bindings, immutable snapshots, run isolation, and model input validation. B05–B10 cover exact caps, denial precedence, clock behavior, and atomic errors. B11–B13 cover canonical identity, streaks, and safe diagnostics. B14–B18 exercise the real memory, parser, and dispatcher boundaries, including window failure before admission, withheld calls, revoked grants, irreversible charges, and repetition after eviction.

Dan runs the following from `/home/danish/projects/Multi-Agent-System/moonlight` in Bash with uv 0.14.0 and access to the managed Python pin and locked packages.

```bash
git rev-parse HEAD
git status --short -- . ':(exclude)PLANNER.md'
git hash-object src/moonlight/runtime/execution_budget.py tests/runtime/test_execution_budget.py
./scripts/check.sh
echo $?
uv run --no-sync python -m unittest -v tests.runtime.test_execution_budget
echo $?
```

Expect setup and all four phases to pass, both checks to exit `0`, and 264 full-suite passes including the 246 baseline IDs and 18 focused passes. Expect zero type warnings, failures, errors, skips, expected failures, unexpected successes, and discovery errors. Match Dan's results and applicable CI evidence to the reviewed revision, working tree, and both Python blob IDs.

## 9. Expected acceptance results

Criteria A–C cover strict validation and isolation, exact irreversible accounting and stable stops, and private repetition tracking. B14–B18 demonstrate criterion D by counting the complete request once, withholding denied work, and preserving independent authorization. Criterion E requires the approved file scope, inspection of existing interfaces, and focused and regression evidence tied to the reviewed candidate.

## 10. Ambiguities, risks, and checkout observations

No material ambiguity or instruction conflict surfaced. `main` is at `f3de1ea9fb28b6d94000028c0c54fb40cdd6c380`, with the untracked Task 09 contract as the only pre-existing change. The module records show acceptance of Tasks 03, 07, and 08, and all three Task 08 Python blobs match its completion report. The 246 passes are historical evidence. No checks ran during this review. The duration cap governs admission, so an admitted call can finish after the deadline. Correct charging depends on the trusted caller supplying the count for the exact built request and using each admission once.

## 11. Proposed deviations

None.

**Awaiting Dan’s approval to implement this task.**
