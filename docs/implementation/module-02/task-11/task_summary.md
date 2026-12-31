# Module 02 · Task 11 · Understanding report

## 1. Task and objective

Implement contract revision 1 of **Agent Termination and Failure Handling** so callers of `run_agent_loop` can identify why a run stopped and see what work was verified and what budget was charged.

## 2. Observable functionality

Return a frozen `AgentLoopResult` with `status`, `reason`, `answer`, `completed_step_ids`, `budget` and `tool_error_code`. Ordinary stops return `completed`, `blocked`, `failed` or `budget_exhausted`. Initialized-run cancellation raises `AgentLoopCancelled`, an `asyncio.CancelledError` subclass carrying a `cancelled` result and the fixed text `Agent loop cancelled`. Only a valid final decision after all effects have been verified and committed supplies an answer.

## 3. Implementation approach and sequence

Add the schema, cancellation subclass and optional keyword-only `clock_ns` in the existing loop module. Construct the budget before managed execution, classify failures at their operation boundaries using the contract’s mapping, and cache plan-ordered IDs after each verified memory commit. Construct terminal results synchronously from those IDs and `budget.snapshot`. Preserve incomplete attempt recording for canonical dispatch failures and false or non-bool verifier verdicts. Then add the checkpoint guard, migrate the affected L10 assertions and write T11-01–T11-18.

## 4. Existing files to modify

- `src/moonlight/runtime/agent_loop.py` — add terminal results, cancellation evidence and clock injection.
- `examples/module_02_agent.py` — require `completed` in the existing checkpoint evidence guard.
- `tests/runtime/test_agent_loop.py` — migrate affected L10 assertions to explicit outcomes and retain the existing IDs and behavioral checks.

`docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md` belong to the later documentation stage, after planner review, Dan’s acceptance and separate authorization.

## 5. New files to create

- `docs/implementation/module-02/task-11/task_summary.md` — this understanding report.
- `tests/runtime/test_agent_termination.py` — focused tests and local fixtures after implementation approval.
- `docs/implementation/module-02/task-11/task_completed_summary.md` — verification record after diff and evidence review, or for a concrete blocker.
- `docs/failure-log.md` — absent at inspection and conditional on a failure that qualifies under `AGENTS.md`.

## 6. Engineering practices

Keep the production loop sequential and reuse the budget’s admission order, memory’s verified progress and dispatcher’s canonical codes. Preserve the frozen original tool offer, fresh grants and strict validation before handler entry. Use narrow exception boundaries and fixed diagnostic codes. Use controlled clocks and `asyncio.Event` synchronization in tests, with real dispatch and independently observed writes.

## 7. Exclusions and mistakes to avoid

Exclude retries, refunds, rollback, recovery, persistence, Task 12’s demonstration, live providers and changes to dependency, CI, component or legacy single-turn contracts. Keep the checkpoint JSON and integration assertion intact. A handler acknowledgment, partial write or model claim cannot establish completion. Setup errors and non-cancellation `BaseException` signals propagate. Dan owns all test and check execution.

## 8. Tests, commands and expected outcomes

Retain L10-01–L10-11. Add one discoverable method per T11 ID covering completion and proposal handling (01–06), request and responder failures (07–08), budget denial and precedence (09–10), authorization, dispatch, verification and dependency failures (11–13), cancellation, run isolation and signal propagation (14–17), and diagnostic isolation and fresh-run evidence (18). Inspect the unreachable `no_ready_step` guard and trusted bookkeeping fallback.

Dan runs the following from the repository root with uv 0.14.0 and access to the managed Python 3.11.18 and locked development environment.

```bash
git rev-parse HEAD
git status --short
./scripts/check.sh
echo $?
uv run --no-sync python -m unittest -v tests.runtime.test_agent_loop tests.runtime.test_agent_termination tests.integration.test_module_02_agent
echo $?
uv run --no-sync python examples/module_02_agent.py checkpoint
echo $?
git hash-object src/moonlight/runtime/agent_loop.py examples/module_02_agent.py tests/runtime/test_agent_loop.py tests/runtime/test_agent_termination.py
```

Expect 29 focused and 293 full-suite passes, zero failures, errors, skips, expected failures, unexpected successes, discovery errors or type warnings, and exit 0 for every required command and phase. Expect the exact L10-11 checkpoint JSON with `requirements` and `verification`, two matching records, four model calls, two handler calls and six admissions. The T11 success fixture should record six admissions, 230 tokens and 540 cost units.

## 9. Expected acceptance result

Criteria A–E require truthful completion, immutable evidence of committed progress and charges, immediate stopping with the prescribed classification, cancellation that still propagates to asyncio, and preserved authorization, isolation and regression behavior. The diff review and Dan’s results must identify the same candidate.

## 10. Checkout, ambiguities and risks

Branch `main` at `cb7f4e3ea3e4d2321ed653d6a848489750b837fe`. Before this report, the sole uncommitted file was the untracked `docs/implementation/module-02/task-11/task.md`. The index and tracked working tree were clean. There were no applicable nested `AGENTS.md` files. All five Task 10 file hashes matched its completion report. The capability target retains historical checkpoint wording, and the module records document its acceptance. No blocking conflict found.

T11-09’s second identical proposal is an attempted admission expected to be denied. Duration is checked at admission, and cancelled-result evidence is available at the immediate loop boundary after budget initialization. An interrupted handler can leave an actual write without a verified step.

## 11. Proposed deviations

None.

**Awaiting Dan’s approval to implement this task.**
