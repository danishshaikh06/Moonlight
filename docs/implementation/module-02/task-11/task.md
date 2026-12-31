# Module 02 · Task 11 · Agent Termination and Failure Handling

## 1. Task overview

**Contract revision 1 · Approved by Dan.** Item 11 of the locked Module 02 checklist, revision 1, 12 tasks. Dependencies: accepted Tasks 09–10 and their underlying Module 01–02 components. Prepared on 31 December 2026 against clean `main` at `cb7f4e3ea3e4d2321ed653d6a848489750b837fe`.

The checklist and progress record document Dan’s acceptance of Task 10 and passing checkpoint: `requirements, verification`, two matching records, four model calls, two handler calls and six admissions. They report 275 passing tests. The five implementation/test blob IDs in Task 10’s completion report match the inspected checkout. These are recorded execution results plus current source inspection; the planner has not run tests or independently rerun CI. The checkpoint prerequisite for issuing this contract is satisfied by those records.

Only Task 11 is assigned. Contract approval permits the understanding stage, not implementation. Dan separately approves the coding agent’s latest understanding report, executes tests and accepts the outcome.

## 2. Objective and purpose

Give a caller an explicit, evidence-bearing outcome when the bounded worker completes, becomes blocked, fails, exhausts its budget or is cancelled. A model’s final proposal must never substitute for verified effects. A failed or cancelled call must never be replayed automatically.

Consume Task 10’s existing `run_agent_loop`, Task 09’s immutable budget snapshots and denial reasons, Tasks 05–08’s validated plan and verified progress, and Module 01’s request building, authorization, dispatch and safe observations. Task 12 will consume these terminal outcomes in the full authentication-planning demonstration. Later orchestration can distinguish a completed assignment from partial work that needs Dan’s intervention.

Dan verifies the change through real loop executions, observed handler writes, exact charges and cancellation tests, alongside the unchanged checkpoint. This teaches the distinction between stopping computation, proving completion and preserving evidence of effects that cannot safely be repeated. Implementing authentication code, isolated workspaces and independent review of a delivered feature remain outside Module 02.

## 3. Scope of implementation

Extend the existing loop and its result in place. Classify stops at the boundary where they occur; retain only verified completed IDs and the final budget snapshot. Preserve cancellation propagation while exposing a cancelled outcome to the immediate caller. Add focused termination tests and adapt Task 10’s exception assertions to the newly approved result contract without removing their behavioral assertions.

The checkpoint needs only a success-status guard. Its CLI, JSON fields, records and counts remain unchanged. The full four-step demonstration and its scenario report belong to Task 12. No change to the locked task list, capability diagram, parsers, memory, dispatcher, budget arithmetic or legacy single-turn API is authorized.

## 4. What to do

Deliver the following observable behavior through the real `run_agent_loop`:

- Return an immutable result with `completed`, `blocked`, `failed` or `budget_exhausted` status, a fixed reason code, verified progress and charges. Include a final answer only for `completed`.
- On cancellation after budget initialization, raise an `asyncio.CancelledError` subclass carrying the same result shape with status `cancelled`. Ordinary callers catching `asyncio.CancelledError` must still observe cancellation.
- Require every planned step to have a verified effect and then a valid final decision before returning `completed`. All effects can be complete while the final model call fails or is denied; that run is not `completed`.
- Preserve previously verified progress on every later stop. A handler acknowledgment, partial write, exception or cancellation cannot establish completion of its current step.
- Stop immediately after a terminal event. Do not ask for a repair response, retry, refund admissions, undo effects or start unrelated work.

The event-to-outcome mapping in section 13 is the authoritative behavior. The caller must not need to parse exception messages or model text to determine status.

## 5. How to do it

1. Inspect the approved files, call sites and existing L10 tests. Record the working-tree state before editing. Define the result fields, literal types and cancellation exception in `src/moonlight/runtime/agent_loop.py` as specified in section 11.
2. Keep one fresh `ExecutionBudget` per invocation. Add only the optional keyword-only `clock_ns` argument described below and pass it directly to that budget. Budget construction remains before the managed execution boundary. Maintain a local tuple of the last successfully committed verified IDs, initially empty, so terminal reporting does not need callbacks or another memory operation.
3. Implement a small local result-construction operation using those IDs and `budget.snapshot`. Update the cached IDs only after `memory.record_tool` successfully commits verified completion. Do not retain raw responses, tool arguments, handler return data or exception objects in results.
4. Replace loop-owned `RuntimeError` stop sites with the mapped terminal results. Use parser `ValueError` only at the parser boundary to identify malformed proposals. Distinguish failures by the operation being performed, not by matching exception strings. Ordinary callback errors are classified according to section 13.
5. Preserve the existing request/count/admission/call order, frozen original offer, fresh grants, bound ready step and real dispatch. A build error consumes no admission. A denied admission starts no call. A failure after admission keeps the charge. Do not call the single-turn API to execute an already obtained response.
6. Preserve actual attempt recording: record canonical tool failures with `completed=False`; record successful dispatch with a false or non-bool verifier verdict as incomplete. Only an exact `True` verifies completion. A verifier exception leaves the current step incomplete. Do not fabricate an observation when the handler or model was interrupted before producing one.
7. Catch cancellation separately around managed execution, construct the cancelled result synchronously and raise `AgentLoopCancelled` with a fixed message and no explicit cause. Do not await cleanup or call any dependency while constructing it. Do not catch other `BaseException` subclasses. No cancellation suppression, shielding, `uncancel`, background jobs or new cancellation-token API.
8. Add the checkpoint’s explicit `status == "completed"` guard to its existing evidence checks, keeping all output unchanged. Update L10 tests only where the return/error contract changes, retaining their IDs, scenarios, event order, call counts, effects, request contents and cancellation checks.
9. Write T11-01–T11-18. Exercise real runtime components with deterministic callbacks and a controlled monotonic clock. Review all tracked and new files against this contract, then hand Dan the commands and stop for results.

## 6. What NOT to do

Do not build a second loop, a generic state-machine framework, retries, resumability, persistence, compensating transactions, idempotency storage, live provider adapters or multi-agent coordination. Do not implement Task 12’s `demonstrate` command. Do not treat `blocked` as permission to replan. Do not expose private reasoning, callback messages, model blockage text or handler data as terminal diagnostics.

Do not weaken existing security or tests to accommodate the return-type change. Do not change earlier component APIs or their exception behavior. Do not edit dependency files, CI, rulebooks, prior task reports or the capability target. No Git mutations, remote operations, paid services or test execution by agents.

## 7. Existing files and components to inspect

All paths are repository-relative. Read-only unless expressly listed for modification in section 8.

| Paths | Purpose |
|---|---|
| `AGENTS.md`; applicable nested `AGENTS.md` files | Approval, file scope, test ownership and evidence rules. Only the root rulebook was found at planning time. |
| `docs/implementation/module-02/checklist.md`, `checklist_completion_summary.md`, `capability_target.md` | Locked item 11, checkpoint gate and Task 12 ownership. |
| `docs/implementation/module-02/task-09/task.md`, `task_completed_summary.md`; `docs/implementation/module-02/task-10/task.md`, `task_summary.md`, `task_completed_summary.md` | Accepted accounting, stop behavior, integration evidence and caller responsibilities. |
| `docs/implementation/module-02/task-07/task_completed_summary.md`; `docs/implementation/module-02/task-08/task_completed_summary.md`; `docs/implementation/module-01/checklist_completion_summary.md` | Verified progress, scope isolation, public observations and historical limitations. |
| `docs/failure-log.md`, if present | Qualifying prior failures. Absent at this planning baseline. |
| `src/moonlight/runtime/agent_loop.py`; `tests/runtime/test_agent_loop.py` | Existing entry point, success result, stop sites and L10-01–L10-10 assertions. |
| `src/moonlight/runtime/execution_budget.py`; `tests/runtime/test_execution_budget.py` | `StopReason`, `BudgetSnapshot`, admission order and irreversible reservations. |
| `src/moonlight/runtime/execution_context.py`, `dependency_evaluation.py`, `short_term_memory.py`, `long_term_memory.py` | Scoped authority, readiness, atomic progress commits and recall failures. |
| `src/moonlight/protocol/model_request.py`, `execution_plan.py`, `agent_decision.py`, `decision_json.py` | Complete request counting, strict parsing and fixed parser errors. |
| `src/moonlight/agents/agent_permissions.py`; `src/moonlight/tools/tool_dispatcher.py`, `tool_registry.py`, `schemas.py` | Grants, canonical tool codes, handler entry and private/public result boundary. |
| `src/moonlight/runtime/tool_turn.py`; `tests/integration/test_tool_turn.py` | Legacy behavior that must remain unchanged. |
| `examples/module_02_agent.py`; `tests/integration/test_module_02_agent.py` | Actual checkpoint caller, fresh-write verifier and exact CLI output regression. |
| `pyproject.toml`, `uv.lock`, `.python-version`, `.github/workflows/ci.yml`, `scripts/check.sh`, `scripts/run_tests.py` | Dependency versions, package discovery and required checks. |

## 8. Files expected to be created or modified

Repository root: `/home/danish/projects/Multi-Agent-System/moonlight`. Create only the task directory and files listed below. No deletions, moves or renames. All code/test folders already exist and have the required package initialization files. No new Python package is needed.

| Order | Exact path relative to root | Action, folder and owner/timing | Responsibility, dependencies, consumer and verification |
|---|---|---|---|
| 0 | `docs/implementation/module-02/task-11/task.md` | Planner prepares this proposal at Dan’s request in **NEW FOLDER** `docs/implementation/module-02/task-11/`, under existing `module-02` | Contract for Dan’s approval and coding-agent understanding; no implementation authority by itself. |
| 1 | `docs/implementation/module-02/task-11/task_summary.md` | Coding agent creates in the placed task folder before implementation | Eleven-item understanding report; Dan reviews and separately approves. |
| 2 | `src/moonlight/runtime/agent_loop.py` | Coding agent modifies existing file/folder after implementation approval | Owns `AgentLoopResult`, terminal literal types, `AgentLoopCancelled`, `run_agent_loop` and local classification helpers; reuses budget, parsing, memory and dispatch. Used by example, L10/T11 tests and future Task 12. |
| 3 | `examples/module_02_agent.py` | Coding agent modifies existing file/folder after approval | Add only explicit completed-status checking to `checkpoint`; consumes the revised result. Verified by unchanged L10-11 and Dan’s checkpoint command. |
| 4 | `tests/runtime/test_agent_loop.py` | Coding agent modifies existing file/folder after approval | Migrate exception assertions to explicit outcomes and add status assertions while retaining every L10 scenario and observable safety assertion. Do not rename existing test methods. |
| 5 | `tests/runtime/test_agent_termination.py` | Coding agent creates file in existing `tests/runtime/` after approval | T11-01–T11-18, own local fixture/callbacks; exercises production loop and dependencies. Do not import private fixtures from another test module. |
| 6 | `docs/implementation/module-02/task-11/task_completed_summary.md` | Coding agent creates in task folder after diff review and Dan’s evidence, or for a concrete blocker | Acceptance mapping, exact revision/file identities, deviations, limitations and final status; planner reviews and Dan decides. |
| 7 | `docs/implementation/module-02/checklist.md` | Coding agent modifies existing file only after report, independent planner review, Dan’s acceptance and separate documentation authorization | Record Task 11 outcome, evidence and approvals; preserve history. |
| 7 | `docs/implementation/module-02/checklist_completion_summary.md` | Coding agent modifies existing file under the same separate gate | Record delivered terminal behavior, cancellation limits and regression evidence; do not claim Task 12 or module completion. |
| Conditional | `docs/failure-log.md` | Coding agent creates in existing `docs/`, or appends if now present, only for a qualifying AGENTS.md failure | One concise entry per cause with date, task ID, failure, confirmed/suspected cause, fix and prevention. Never alter prior entries. |

`tests/integration/test_module_02_agent.py` is read-only: its exact checkpoint expectations remain valid. Additional files or changes require Dan’s approval before proceeding.

## 9. Architectural requirements

Keep classification at the production loop boundary. The budget owns denial precedence and charges; memory owns progress; dispatcher owns authorization, validation and canonical tool failures. Use their results directly. No result may claim an effect that the verifier and memory have not committed.

Returning ordinary terminal failures is an intentional evolution of Task 10’s provisional exception surface, explicitly assigned to this task. Earlier component exceptions still behave as before when those components are called directly. Update the known loop callers, not the component contracts. Keep model final text separate from fixed runtime diagnostics.

Cancellation must remain cancellation to asyncio. Python 3.11 documents propagation of `CancelledError` and warns that swallowing it can break structured concurrency. The proposed subclass carries evidence without returning normally from a cancelled coroutine. A callback-based reporting channel would add mutable external state; normal return of `cancelled` would suppress cancellation. This contract selects the subclass. See [Python 3.11 task cancellation](https://docs.python.org/3.11/library/asyncio-task.html#task-cancellation) and [CancelledError](https://docs.python.org/3.11/library/asyncio-exceptions.html#asyncio.CancelledError).

Capture the subclass at the immediate loop boundary when an application needs its result. Do not promise that cancellation aggregators, repeated awaits, `TaskGroup` or timeout wrappers preserve custom exception attributes. No orchestrator integration is added here.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity:** evolve the existing loop; use small local helpers only for repeated result construction or boundary handling. No generic exception registry or framework.
- **Architecture:** retain one-way product imports and one sequential writer per run. `src/` must not import tests, examples or scripts.
- **Quality:** use precise literal types, frozen result data, fixed reason codes and narrow exception boundaries. Document cancellation delivery and admission-only duration limits in public docstrings.
- **Maintainability:** preserve successful answer/progress/budget access and checkpoint output. Keep the intentional loop error-contract migration explicit and local.
- **Security:** classify without formatting exception objects, raw responses or handler results. Keep grants and completion decisions application-owned.
- **Testing:** assert real effects, withheld calls and exact retained charges. Control callbacks and time, not the runtime under test. Keep all prior safety checks.
- **Change management:** protect unrelated edits, inspect tracked/untracked changes, avoid formatting churn and seek approval before any material deviation. Agents do not run tests or verification scripts.

## 11. Required inputs and outputs

Keep all current keyword-only `run_agent_loop` inputs and their types: `execution`, `limits`, `handlers`, `count_tokens`, `respond`, `verify_effect`, and `long_term_memory=None`. Add `clock_ns: Callable[[], int]` defaulting to `time.monotonic_ns`, passed to `ExecutionBudget`. It is trusted caller infrastructure, never model input. The clock’s validity and monotonicity remain the budget’s responsibility.

Extend the frozen keyword-only `AgentLoopResult` with the following exact fields. No defaults are required; all loop-produced instances must satisfy these invariants.

| Field | Type and invariant |
|---|---|
| `status` | `AgentLoopStatus = Literal["completed", "blocked", "cancelled", "failed", "budget_exhausted"]` |
| `reason` | `AgentLoopReason`, a literal union of the exact reason strings in section 13. No arbitrary diagnostic text. |
| `answer` | `str | None`; the parsed final answer only on `completed`, otherwise `None`. It remains untrusted model text. |
| `completed_step_ids` | `tuple[str, ...]`; only committed verified IDs in plan declaration order; empty before any verified effect. |
| `budget` | Existing immutable `BudgetSnapshot`; all admitted charges retained. Its `stop_reason` is non-`None` exactly when a budget denial has occurred. |
| `tool_error_code` | Existing `ToolErrorCode | None`; canonical code only for `reason == "tool_error"`, otherwise `None`. |

No additional raw message, model blockage reason, trace, callback reference or handler data field. The fixed `reason` is the diagnostic. The model’s blocked reason is intentionally not copied into the result.

Define `AgentLoopCancelled(asyncio.CancelledError)` with `result: AgentLoopResult` and fixed exception text `"Agent loop cancelled"`. The loop raises it with a result whose status/reason are both `cancelled`. Ordinary non-cancellation terminal events return `AgentLoopResult`; cancellation does not return normally. An immediate caller may catch this specific exception to inspect `result`, then propagate cancellation according to its own boundary policy.

Example result semantics: denial before the final model call yields `status="budget_exhausted"`, `reason="budget_denied"`, `answer=None`, all verified IDs, the five admitted steps of the two-step fixture, and `budget.stop_reason="steps"`. It is not completion merely because both writes occurred.

## 12. Dependencies and integration requirements

Inspected configuration pins managed Python 3.11.18, uv 0.14.0, Ruff 0.17.8 and basedpyright 1.40.3. `pyproject.toml` declares Pydantic `>=2,<3`; `uv.lock` resolves 2.14.4 with pydantic-core 2.50.5. NumPy is already declared but unused by this task; its Python 3.11 resolution is 2.4.6. These are repository declarations/resolutions, not a claim about a newly inspected installed environment.

Use the standard library’s asyncio, dataclasses, typing and unittest plus the existing product components. No installation, lock regeneration, dependency, migration, service or configuration change is needed by this task. Current `scripts/check.sh` includes `examples` in lint and format checks, and basedpyright’s configured scope includes it too; the earlier Task 10 note about omitted example checks is historical.

The new test file is discovered by the existing runner. Keep the `moonlight:main` CLI and Module 01 integration tests unchanged. No database rollback applies; in-memory writes already performed are retained.

## 13. Error handling requirements

The managed execution boundary begins after successful construction of `ExecutionBudget`. Invalid trusted setup or failure of the initial clock reading propagates as its existing exception before any model or handler call; no synthetic snapshot is invented. For an initialized run, use this complete mapping.

| Observed event | Status / reason | Additional requirements |
|---|---|---|
| All plan steps verified, followed by valid final decision | `completed` / `final_answer` | Preserve answer, IDs and exact charges; no further call. |
| Valid blocked decision in action or final phase | `blocked` / `model_blocked` | Do not copy the model reason; retain prior verified IDs. A blocked envelope in the planning phase is an invalid plan. |
| Incomplete progress with no ready step | `blocked` / `no_ready_step` | No call or progress invention. Defensive invariant path; a validated finite DAG with consistent progress should not reach it. |
| `ValueError` from plan parser | `failed` / `invalid_plan` | Includes empty plan, bad references, cycles and decision envelope supplied as a plan. No handler entry. |
| `ValueError` from decision parser | `failed` / `invalid_decision` | Includes malformed, empty or ambiguous responses in action/final phase. No action from the rejected response. |
| Final decision before all steps verified | `failed` / `premature_final` | No final answer or new completion. |
| Tool decision in final phase | `failed` / `unexpected_tool` | No tool admission, handler entry or verifier call for that proposal. |
| Request construction fails, including context overflow, invalid/raising counter, grant read during build or mismatched knowledge scope | `failed` / `request_failed` | Failed build adds no admission; no responder for that request. Context-window failure is distinct from cumulative budget exhaustion. |
| Responder raises ordinary `Exception` | `failed` / `model_failed` | Keep the model admission; do not parse or retry. |
| Budget admission returns a `StopReason` | `budget_exhausted` / `budget_denied` | Preserve exact first reason in snapshot; denied call never starts. Do not replace budget precedence with loop rules. |
| Dispatch produces any canonical failure, including hidden tool | `failed` / `tool_error` | Set `tool_error_code` to `TOOL_UNAVAILABLE`, `INVALID_ARGUMENTS` or `TOOL_FAILED`; record incomplete attempt. No verifier or retry. |
| Verifier returns exact `False` | `failed` / `effect_unverified` | Record incomplete success observation; preserve any actual write, but do not complete the step. |
| Verifier raises ordinary `Exception` or returns a non-bool | `failed` / `verifier_failed` | Never advance progress. Non-bool verdict records incomplete attempt; no raw diagnostic. |
| Other ordinary exception after budget initialization | `failed` / `dependency_failed` | Covers fresh grant failure immediately before dispatch, admission clock errors, unexpected parser errors other than `ValueError`, and internal progress/recording failures. Preserve last committed IDs and charges. |
| `asyncio.CancelledError` from any managed operation | `cancelled` / `cancelled`, carried by `AgentLoopCancelled` | Propagate as cancellation with fixed text; retain prior verified IDs and admissions; no further callback, retry or synthetic completion. |

Classification follows actual sequential execution. Parsing precedes tool admission; denial precedes authorization/dispatch; dispatch failure precedes verification. Do not probe later operations to choose a different reason. Once a terminal result is selected, return or raise immediately without another await. A cancellation delivered during a managed operation takes the cancellation path rather than its ordinary-exception mapping. Do not claim detection of cancellation requested only after the coroutine has already finished.

Duration is an admission check, not a timeout. A long-running callback is not interrupted by this cap; external task cancellation is the interruption mechanism. The budget’s denial order remains duration, steps, tokens, cost, repetition. Failure, blocked status or cancellation cannot refund earlier admissions. Partial writes do not imply rollback or retry safety.

`KeyboardInterrupt`, `SystemExit` and other non-cancellation `BaseException` signals propagate unchanged. Do not catch `BaseException` broadly. Do not stringify exceptions even to choose a classification. Suppress explicit exception chaining for the new cancellation wrapper; it is not a sanitized traceback container, so callers must not publish arbitrary tracebacks or exception internals as diagnostics.

## 14. Security requirements

Original-offer membership, current grants and strict argument validation must still precede handler entry. A hidden tool stays unavailable even if the responder mutates the request or grants later expand. A revoked grant still denies execution. Do not use model claims, blocked text or final text as authority or completion evidence.

Use synthetic canary values to show that callback diagnostics and handler return data do not enter fixed result fields, cancellation text or later model requests. A successful answer is explicitly untrusted model output, not a guarantee of secret redaction. Do not put secrets in test fixtures, reports or command output. Result evidence is run-local and must not leak another run’s IDs or accounting.

## 15. Testing instructions

The coding agent writes tests; **Dan alone executes all tests and checks**. Use one discoverable method per T11 ID, grouping variants with subtests. Retain all 275 baseline methods and their IDs; migrate L10 exception assertions only as authorized above. Do not replace the loop, parsers, memory, budget or dispatcher with mocks. The new module owns its small fixtures; real in-memory writes are the evidence source.

Shared fixture unless stated otherwise: two dependent steps `requirements` then `verification`, distinct valid `create_task` arguments, fresh matching writes, a granted `planning.planner`, counts 21/32/43/54, reserve 20, context window 100, input rate 2, output rate 3, six allowed admissions and otherwise generous limits. Successful totals are six steps, 230 tokens and 540 cost units. Record callback entries and actual writes independently of returned results. For every stop assert status, reason, answer absence, exact completed IDs, expected budget snapshot, optional tool code and absence of further entries.

| ID | Setup, inputs and exact action | Expected result and effects | Criteria |
|---|---|---|---|
| T11-01 | Execute all four responses through the two real writes and exact-True verifier; attempt ordinary field assignment on result and snapshot | `completed/final_answer`, expected answer and IDs, 4 model/2 handler calls, totals 6/230/540, no tool code or stop reason; frozen objects reject assignment | A,B |
| T11-02 | Substitute valid blocked decision at first action, second action and final phase in separate runs; include a synthetic private reason | `blocked/model_blocked`, 2/3/4 model entries, 0/1/2 writes and corresponding verified IDs; no copied blockage text, no next call | A,B,E |
| T11-03 | Supply empty plan, unknown prerequisite, cycle, malformed JSON and blocked envelope as planning response | `failed/invalid_plan`, one charged model call, no handler or verified IDs; fixed diagnostics | A,C |
| T11-04 | Supply empty/malformed/ambiguous decision during first action and final phase | `failed/invalid_decision`, no action from rejected response; final-phase variants retain both completed IDs and charges | A,B,C |
| T11-05 | Supply final decision before first write and after only the first verified write | `failed/premature_final`, answer absent, no invented progress or dependent write | A,B,C |
| T11-06 | Supply a valid tool proposal after both steps complete | `failed/unexpected_tool`, four model and two handler entries, six admissions; no seventh tool admission | A,C |
| T11-07 | Overflow context at planning, action and final builds; separately make counter return bool, zero or raise with private text | `failed/request_failed`; build failures add no admission or responder call; preserve earlier writes/IDs; no diagnostic leakage | B,C,E |
| T11-08 | Raise ordinary exceptions with private text inside planning/action/final responder | `failed/model_failed`, admitted call charged, no retry; prior verified IDs retained; no exception text in result | B,C,E |
| T11-09 | Separately deny by steps at first tool and final model, tokens and cost at a later model, duration at an exact clock boundary, and repetition on the second identical admitted-tool proposal | `budget_exhausted/budget_denied`, exact corresponding stop reason, unchanged counters for denied admission and zero denied-call entries. For repetition, two independent steps may intentionally request the same task content; verifier must attribute each fresh write | B,C |
| T11-10 | With controlled clock, allow admission just before duration threshold and deny at threshold; arrange simultaneous exhausted caps; also complete a run with exact-fitting caps | Existing duration-first precedence and exact-fit rules preserved; no sleep-based timing. Snapshot retains first denial; success only with final call admitted | B,C |
| T11-11 | Mutate request to advertise a hidden tool, revoke an originally offered grant, supply invalid arguments, omit handler, and have a handler write then raise | `failed/tool_error` with canonical code. Hidden/revoked/invalid/missing binding: zero handler entries. Write-then-fail: one retained write, no completion, verifier or replay. Tool admission remains charged | B,C,E |
| T11-12 | Return success acknowledgment with missing/stale/wrong write; separately return False, integer 1, or raise in verifier after a write | `effect_unverified` for false effect check; `verifier_failed` for non-bool/exception. No current-step completion or dependent call; actual writes remain and no replay occurs | A,B,C,E |
| T11-13 | Raise/return invalid grants during planning build and during fresh pre-dispatch read; recall a different-project store; use a clock that becomes invalid after construction | `request_failed` at build/recall, `dependency_failed` at pre-dispatch/admission clock. Assert exact entry boundary, retained charges, no handler or disclosure after fault | B,C,E |
| T11-14 | Suspend planning, second-action and final responder using asyncio Events; cancel the running task after entry. Capture `AgentLoopCancelled` immediately around `await run_agent_loop`, retain its result, then re-raise | Outer task remains cancelled and raises `CancelledError`; captured result is `cancelled/cancelled`, preserves 0/1/2 verified IDs and all admissions. Fixed exception text; no later entry | B,D,E |
| T11-15 | Suspend a handler before write and after a recorded write, separately during first and second step; cancel after an Event signals the chosen boundary | Cancellation propagates; interrupted step never completes; prior step remains verified. Already performed write survives; exactly one current handler entry, no verifier or replay | B,D |
| T11-16 | Interleave two real loop invocations with different run/project IDs; stop one by cancellation or failure while the other completes | No shared terminal state, progress, facts or budget. Completed run has expected records; interrupted run stops independently | B,D,E |
| T11-17 | Supply invalid trusted execution/limits and initial clock failure; separately raise a custom non-cancellation `BaseException` inside a responder | Setup errors propagate before model/handler entry; process-control-like signal propagates unchanged rather than becoming a result. Use a harmless custom subclass, not an actual process exit | C,D |
| T11-18 | With a partial-success fixture, make second handler fail with a synthetic canary; inspect result fields and subsequent requests, then perform another independent invocation | Fixed result has no raw return/error data, previous returned snapshot stays unchanged, no calls occur after the first terminal result, and the independent invocation uses fresh budget/progress | B,C,E |

Use event synchronization for cancellation; test timeouts only prevent hung tests. No sleeping to exhaust duration. The defensive `no_ready_step` branch and unexpected failures of trusted internal bookkeeping are inspection-only: immutable validated DAGs and atomic real memory cannot naturally produce them. Review that branch’s immediate stop and the generic fallback without replacing the dependencies under test. Parser, budget arithmetic, memory and authorization edge cases remain covered by their retained suites. Persistence, distributed concurrency, benchmarks and live-provider reliability are outside scope.

**Dan’s handoff:** working directory `/home/danish/projects/Multi-Agent-System/moonlight`, uv 0.14.0 available, managed Python pin and locked development environment accessible. `scripts/check.sh` performs its existing setup/sync and all four checks; agents must not run it. Run these commands and record each exit immediately:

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

Expected: 29 focused methods (11 retained L10 plus 18 T11), 293 full-suite methods (275 retained plus 18), every required phase and command exit 0, zero failures/errors/skips/discovery errors/expected failures/unexpected successes, and zero type warnings. Counts assume no unrelated baseline additions; reconcile any changed baseline rather than deleting tests to match a number. Checkpoint JSON remains exactly the L10-11 expectation, with two matching records, IDs `requirements, verification`, calls 4/2 and admissions 6.

Request Dan’s actual collected/run/pass/fail/error/skip counts, test IDs, setup and phase outcomes, warnings, command exit statuses, checkpoint JSON, tested revision and the four candidate blob IDs. Missing evidence, unexpected skips or stale results prevent completion. Separate environment failures from implementation failures. After any correction or formatting change, identify stale evidence and hand off rerun commands. End the implementation handoff with **Awaiting Dan’s test results**.

## 16. Expected results and gains

Callers can distinguish successful completion from a model blockage, invalid response, failed effect, exhausted budget or cancellation while inspecting the verified work and reservations already incurred. The same accepted checkpoint still works. This provides the termination boundary required for Task 12’s integrated scenarios and later orchestration, without claiming recovery, rollback or safe automatic replay.

## 17. Acceptance criteria

- **A — Explicit outcomes and truthful completion:** fields and reason/status combinations match sections 11–13; only verified complete work plus a valid final decision yields `completed`. T11-01–06 and T11-12; inspect `no_ready_step` guard.
- **B — Evidence retained:** every terminal path reports only committed IDs in plan order and actual irreversible budget reservations, with immutable snapshots and isolated runs. T11-01–02, T11-04–05, T11-07–16, T11-18; inspect cached-progress update order.
- **C — Immediate safe stop:** rejected, failed or denied calls cannot proceed or replay; mappings preserve dispatcher codes and budget precedence. T11-03–13, T11-17–18 and retained L10 safety assertions; inspect generic fallback and defensive guard.
- **D — Cancellation and signals:** initialized-run cancellation propagates through the subclass with safe evidence, no further calls or false completion; setup and other process-control signals retain documented behavior. T11-14–17 and retained L10-09.
- **E — Security and regression:** no raw diagnostics in terminal metadata, original offer/current authority remain enforced, and no cross-run leakage. T11-02, T11-07–08, T11-11–14, T11-16, T11-18 plus L10-01/05/10. Dan’s unchanged checkpoint and full required checks pass for the reviewed candidate, retaining all baseline methods including Module 01 single-turn tests. Diff contains only authorized files.

## 18. Completion checklist

- [ ] Dan approves this contract. Coding agent reads the complete contract, root/applicable instructions, relevant decisions and current source/tests/configuration; checks `git status --short`, tracked and staged diffs excluding root `PLANNER.md`; protects pre-existing work.
- [ ] Before implementation, coding agent creates only `task_summary.md` with eleven items: task/objective; observable functionality; approach/sequence; existing exact paths and reasons; new exact paths and reasons; practices; exclusions; tests/commands/expected outcomes; acceptance result; ambiguities/risks; deviations. Use “None” where appropriate. End with **Awaiting Dan’s approval to implement this task.** End the turn. No installs, formatting, tests, scaffolding or other edits in this stage.
- [ ] Dan separately approves the latest understanding report. Recheck the tree, implement only this task, write tests and inspect every changed/new line. Stop for approval before material interface/scope changes or conflicting edits. If Ruff is already installed/configured, formatting only changed Python files with `uv run --no-sync ruff format` is permitted after approval; Dan still runs all checks.
- [ ] Hand Dan section 15’s commands and evidence requirements. Say **Awaiting Dan’s test results** and stop. Do not mark completion while waiting.
- [ ] Review Dan’s evidence against criteria A–E and candidate identities. Write `task_completed_summary.md` with implementation summary, created/modified/deleted paths, criterion-by-criterion inspection versus execution evidence, commands/counts/exits/revision, edge/security/regression results, deviations and approvals, remaining issues and exactly one AGENTS.md status: `COMPLETED`, `COMPLETED WITH KNOWN ISSUES`, `BLOCKED` or `FAILED`. Missing required evidence rules out completion; confirmed required failure is `FAILED`. Append a failure-log entry only if AGENTS.md requires one. **Stop after writing the report.**
- [ ] Independent planner review and Dan’s explicit acceptance occur before documentation updates. Only after Dan separately authorizes documentation, update both module records. If earlier outcomes are missing, inspect each relevant prior contract’s section 18, its completion report and approval evidence; preserve history, never invent acceptance, and ask Dan about unresolved gaps before recording affected outcomes.
- [ ] Record Task 11’s verified behavior, test/cancellation/checkpoint evidence, limitations and approvals, then stop again. Do not start Task 12 or declare Module 02 complete. Another task requires Dan’s explicit instruction.

## 19. Known constraints and assumptions

The latest capability target removes the earlier PROPOSED heading and retains Dan’s approval, but its baseline narrative and PLANNED Task 10 diagram describe the earlier target state. Current source and acceptance records establish the delivered checkpoint. This contract does not revise that target or its diagram.

The initialized run assumes trusted non-reentrant callbacks, a read-only token counter and cooperative async callbacks that propagate cancellation. Cancellation before the coroutine begins or before budget construction completes cannot yield an initialized-run snapshot. Cancellation cannot guarantee interruption of blocking synchronous code or callbacks that suppress it. A partial effect may survive any failure; verified IDs deliberately under-report uncertain effects rather than claim completion.

`AgentLoopCancelled.result` is available at the immediate loop boundary; it is not durable state or a guarantee about every asyncio aggregation mechanism. Duration remains admission-only. Counter and cost accuracy remain the trusted caller’s responsibility. The result’s final answer is untrusted text. No terminal-result serialization format beyond the existing checkpoint is introduced.

No blocking repository discrepancy was identified for planning this task. The result schema, exception subclass, ordinary-failure return behavior, optional clock and limited L10 assertion migration are proposed here for Dan’s contract approval. If implementation discovers that these cannot preserve the stated boundaries, stop and propose the smallest correction before changing the contract or file scope.
