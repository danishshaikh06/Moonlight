# Module 02 · Task 10 · Agent Loop and ReAct Execution

## 1. Task overview

**Proposed contract, revision 1. Awaiting Dan’s approval.** Locked Module 02 checklist revision 1, item 10 of 12. Inspected clean main at f71551e4bf5c66002c12a9504a9a7049ea8f08f8. The capability target at this revision ends with Dan’s approval. Task 09 is accepted, with 264 baseline tests reported passing. This assignment delivers the two-step checkpoint. Dan retains test execution and acceptance authority.

## 2. Objective and purpose

Turn a trusted assignment into independently observable planning effects through one sequential, bounded worker. Consume Module 01’s scoped request, advertised tools, strict arguments, authorized dispatch and public observations, and Module 02’s registered identity, tagged decisions, plan validator, dependency evaluation, memory and admissions. Task 11 will consume the loop’s stop points to classify terminal outcomes. Task 12 will exercise the same runtime in the full authentication-planning demonstration.

## 3. Scope of implementation

One asynchronous run obtains one model-generated plan, acts on ready steps and requests a final decision. Supply the runtime entry point, the smallest compatible extension to counted memory requests, the offline checkpoint and tests in section 8. The checkpoint uses real scoped contexts, permissions, parsers, dependency evaluation, budget, dispatch, memory, handler writes and effect checks. Only the responder simulates the model.

## 4. What to do

For “Plan a user authentication feature”, create a requirements-planning task followed by its dependent verification-planning task. Four separate model responses supply a plan, two tool proposals and a final answer. Report the two completed IDs in order, both observed task records, four responder entries, two handler entries and six admitted steps. Compute these from execution. Make the command exit unsuccessfully on any mismatch. The second action request must carry the first action’s public observation and verified progress.

## 5. How to do it

1. Extend ShortTermMemory.build_request with an optional keyword-only request instruction. With its default, preserve all existing behavior. Add supplied phase and step information as scoped task data before the existing builder counts the request. Keep the trusted role and system prompt intact.
2. Construct one fresh ExecutionBudget from the supplied execution and limits. Build the planning request with build_model_request, a scoped copy of the original context, a planning instruction describing the expected plan envelope, current grants and the bound token limits. Preserve original facts. Use the existing parsers’ formats. No preloaded plan.
3. For every phase, capture the actual counter result from the successful build, freeze the advertised tool names before exposing the request to the responder, and admit that exact input count immediately before the single await of respond. Count all phase instructions and any schema text actually sent. Never rebuild or append content after counting. A failed build consumes no admission. A denied admission makes no call.
4. Parse the first response with parse_execution_plan. Construct ShortTermMemory for this run and plan. Select the first ready ID in plan order from memory.progress. Bind the corresponding PlanStep locally across the entire attempt. Include its ID, instruction and expected decision format in the counted action request. Pass any optional approved long-term store to memory.build_request for fresh scoped recall on subsequent requests. Fail closed on scope mismatch.
5. Parse each subsequent response once with parse_agent_decision. For a tool proposal with a selected step, call admit_tool once. On admission check original offer membership, then call dispatch_tool_result for an offered name with newly read effective grants. A hidden name produces the canonical unavailable outcome. Preserve dispatcher validation and failure precedence. Do not invoke AgentExecutionContext.run_turn or run_tool_turn to execute an already obtained proposal.
6. For an actual successful dispatch, ask the trusted effect verifier once about this run, bound step and call. Only an exact true result permits completion. Record the actual outcome with record_tool, using false for a failed dispatch or missing effect. A tool failure or unverified effect stops iteration. A verifier exception also aborts without granting progress. No retries. On verified success, use the updated progress for the next selection.
7. After all steps complete, send one counted, admitted final-request turn with verified progress. Accept a final proposal only in that state. Return the answer and execution evidence. Enforce the other stop conditions in section 13 before any further call.
8. Implement the checkpoint as a caller of this entry point. Use distinct expected CreateTaskArgs for the two steps. The handler writes the validated fields to a run-local collection on invocation. Verify the new write for the current attempt against the expected step-specific record and run-local write position. Reject stale, absent and mismatched writes. Verify the requested observation and progress before the responder issues the second action. Print inspectable JSON on success.

## 6. What NOT to do

Exclude Task 11’s terminal taxonomy, Task 12’s four-step demonstration, live providers, durable storage, code generation, workspace execution and multiple workers. Avoid model-supplied authority or completion flags, private reasoning transcripts, blanket retries, raw handler output in requests, hard-coded success counters and mock replacements for runtime components. Preserve the legacy single-turn protocol and CLI.

## 7. Existing files and components to inspect

Paths are repository-relative. Read each group for the indicated boundary.

- AGENTS.md, docs/implementation/module-02/{checklist.md,checklist_completion_summary.md,capability_target.md}, and the task.md and task_completed_summary.md in that module’s task-03 through task-09 directories. Recover approved behavior, scope and caller responsibilities. Check docs/failure-log.md if present.
- docs/implementation/module-01/checklist_completion_summary.md and tests/integration/test_tool_turn.py. Preserve the offline legacy turn.
- src/moonlight/agents/{agent_registry.py,agent_permissions.py} and src/moonlight/runtime/{execution_context.py,tool_turn.py}. Inspect scoped grants, callback ordering and original-offer snapshot.
- src/moonlight/protocol/{model_request.py,execution_plan.py,agent_decision.py,decision_json.py}. Inspect request counting, distinct envelopes and bounded decoding.
- src/moonlight/tools/{schemas.py,tool_registry.py,tool_dispatcher.py}. Inspect typed handler arguments, fresh authorization, canonical errors and serialization.
- src/moonlight/runtime/{dependency_evaluation.py,short_term_memory.py,long_term_memory.py,execution_budget.py} and matching tests/runtime/test_*.py. Reuse ordering, verified progress, isolated scope and irreversible reservations.
- pyproject.toml, uv.lock, .python-version, .github/workflows/ci.yml, scripts/check.sh and scripts/run_tests.py. Inspect settings and unittest discovery before handoff.

## 8. Files expected to be created or modified

Repository root is /home/danish/projects/Multi-Agent-System/moonlight. Section 7 paths are read-only except the expressly listed updates below. No deletions or renames.

| Order | Path relative to root | Owner, timing and purpose | Consumer and verification |
|---|---|---|---|
| 0 | docs/implementation/module-02/task-10/task.md | Dan places this contract in **NEW FOLDER** task-10 under existing module-02 | Coding agent reads after contract approval |
| 1 | docs/implementation/module-02/task-10/task_summary.md | Coding agent creates in placed task folder during understanding | Dan reviews all eleven items before implementation |
| 2 | src/moonlight/runtime/short_term_memory.py | Coding agent modifies existing file after implementation approval to include the loop instruction before counting | Existing callers and new loop, tested by earlier memory cases and L10 cases below |
| 3 | src/moonlight/runtime/agent_loop.py | Coding agent creates in existing runtime package. Owns run_agent_loop, its success result and sequential control flow | Example, runtime tests, future termination work |
| 4 | examples/module_02_agent.py | Coding agent creates script in **NEW FOLDER** examples at repository root after implementation approval. Owns checkpoint inputs, responder, real handler, effect check and command | Dan and integration test exercise the script |
| 5 | tests/runtime/test_agent_loop.py | Coding agent creates in existing test package. Exercise real loop with controlled boundary inputs | Dan’s focused run and discovery |
| 6 | tests/integration/test_module_02_agent.py | Coding agent creates in existing integration package. Invoke same checkpoint CLI and inspect output | Dan’s focused run and CI discovery |
| 7 | docs/implementation/module-02/task-10/task_completed_summary.md | Coding agent creates after diff review and Dan’s evidence, or for a concrete blocker | Planner independently reviews, Dan decides |
| 8 | docs/implementation/module-02/checklist.md and docs/implementation/module-02/checklist_completion_summary.md | Coding agent modifies both existing files only after report, planner review, Dan’s acceptance and separate documentation authorization | Record Task 10 evidence, checkpoint result and Dan’s decision, then stop |

Only append to docs/failure-log.md under the repository’s qualifying-failure rule. No other file actions. The examples folder contains a runnable script and need not be an importable package.

## 9. Architectural requirements

The application supplies authority, limits, handlers and verification. The model supplies untrusted proposals. Runtime imports only product packages and the standard library. Keep per-run state local and each writer sequential across awaits. Preserve frozen plan and trusted step identity even if a responder mutates its request. The verifier is an application trust boundary. For this checkpoint, evidence is a new record in the actual handler’s collection. Generic production verification remains outside scope.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

Keep admission paired visibly with the call it covers. Share small local operations only where they remove duplicated behavior. Reuse parsers, dependency evaluation, budget, dispatch and memory without reproducing their rules. Use descriptive typed interfaces and fixed public diagnostics. Keep the memory extension backward compatible. Test real writes, progress and withheld calls. Protect pre-existing edits and review all new files as well as tracked diffs. Seek approval before material deviations.

## 11. Required inputs and outputs

Proposed interface for this contract: async run_agent_loop with keyword-only execution (AgentExecutionContext), limits (BudgetLimits), handlers (mapping of names to ToolHandler), count_tokens (ModelRequest to int), respond (async ModelRequest to str), verify_effect (synchronous trusted callable taking execution, PlanStep, ToolDecision and successful ToolSuccess, returning bool), and optional long_term_memory defaulting to None. Use the existing monotonic budget clock. Return a frozen success result with the final answer, completed step IDs in plan order and the final BudgetSnapshot. Keep handler records and observed call counts in the checkpoint caller. A model answer remains untrusted text.

Use step IDs requirements and verification, with verification depending on requirements. Each recorded task contains the validated title, description, department and priority. Print one JSON object with completed_step_ids, records, model_calls, handler_calls and admitted_steps. Records must match the two expected distinct tasks in order. Use synthetic, publicly displayable fixture data.

## 12. Dependencies and integration requirements

Use repository-managed Python 3.11.18, uv 0.14.0, locked Pydantic 2.14.4 and the standard library including asyncio and unittest. Existing Ruff 0.17.8 and basedpyright 1.40.3 settings apply. No package, lockfile, configuration, environment service or migration changes. The example executes with the installed project in the synced repository environment. The existing discovery script includes tests/integration. Existing lint, format and type scopes omit examples, so Dan also checks the new script explicitly.

## 13. Error handling requirements

Stop immediately on invalid plan/decision, premature final, blocked proposal, tool proposal after all steps complete, unavailable ready work with incomplete progress, denial, tool failure or unverified effect. Propagate existing builder/parser failures and cancellation. Use fixed, distinguishable internal errors or messages for loop-owned stops, retaining the budget’s first denial reason and canonical tool failure code. Never return a success result on these paths. Validate a verifier result as a real bool. Trusted callback errors abort without replay or additional calls. Do not echo callback diagnostics in checkpoint output. No admission refund or rollback. Cancellation after a write can leave the write present. Task 11 owns application-level classification.

## 14. Security requirements

Use the registered planning.planner with assignment-scoped tasks:create in the successful checkpoint. Keep policies, fresh grants, handlers, memory writes and limits application-owned. Never accept step bindings, permission changes or progress assertions from tool arguments. Reauthorize an originally offered name against fresh grants immediately before dispatch. A changed request cannot expand the original offer. Treat plan instructions as untrusted task data. Only canonical observations enter later requests. Supply no secrets or sensitive values in fixtures.

## 15. Testing instructions

Write one discoverable test method per ID. Group variants inside the named method with subtests. Use actual runtime components. Instrument model, counter, verifier and handler boundaries to observe entry order, input and effect. Use separate run state for each variant.

| ID | Setup and action | Expected observation | Criterion |
|---|---|---|---|
| L10-01 | Run two dependent steps, inspecting the four complete requests in the counter and responder | Matching phase/step content, the second action includes first completion and public acknowledgment, final follows both verified writes, no private handler field anywhere in requests | A,B,C |
| L10-02 | Give planning a cyclic plan, then separately a decision envelope | One admitted model call, parser rejection, zero handler entries | A,D |
| L10-03 | Vary the counter to overflow the planning window and later the action window | No responder entry for a failed build, no handler or subsequent call | A,D |
| L10-04 | Use distinct deterministic input counts and reserve, verify exact totals on success. Set step caps to deny first tool or final model in separate runs | Snapshot matches exact input, output reserve, configured rates and all admissions. At denial the first reason is steps and the denied call never starts | A,D |
| L10-05 | Mutate request to add a hidden tool, then separately revoke an originally offered tool before dispatch | Unavailable, zero handler entries, no verifier or next call | C,D |
| L10-06 | Return malformed decision, early final, blocked proposal and tool after exhausted plan in separate runs | Distinct appropriate stops, no dispatch from offending response, no later model call | B,D |
| L10-07 | Give create_task invalid arguments, then separately raise inside a handler after recording a write | Fixed dispatcher failure in each case, zero and one handler entries respectively, no verification, replay or further progress | C,D |
| L10-08 | Return successful handler dictionaries with missing, stale or wrong write evidence. Separately return a non-bool verifier value or raise in verifier | No successful completion or dependent request, each admitted handler entered once | B,C,D |
| L10-09 | Suspend model or handler, cancel the running coroutine and observe entry counts | Cancellation propagates, no retry or subsequent call | D |
| L10-10 | Interleave two runs with distinct contexts and stores, then supply a mismatched store | Facts and verified progress stay scoped, mismatched recall prevents the affected action request from reaching the responder | B,C |
| L10-11 | Run the checkpoint as a subprocess via the active Python executable from repository root | Exit 0, parse actual JSON, assert exact IDs, independently expected records and counts 4, 2, 6 | E |

Use the run-local handler and verifier in the checkpoint, and exercise missing/wrong writes against the same verification logic if necessary to establish it rejects them. Check budget limit arithmetic and denial priority beyond the wiring above via the retained Task 09 suite. External persistence, throughput and deployment tests are outside this in-process assignment.

**Dan’s commands**, from the repository root with uv 0.14.0 and access to the managed Python pin and locked packages. Record the exit status immediately after each command.

~~~bash
git rev-parse HEAD
git status --short
./scripts/check.sh
uv run --no-sync python -m unittest -v tests.runtime.test_agent_loop tests.integration.test_module_02_agent
uv run --no-sync ruff check examples/module_02_agent.py
uv run --no-sync ruff format --check examples/module_02_agent.py
uv run --no-sync basedpyright examples/module_02_agent.py
uv run --no-sync python examples/module_02_agent.py checkpoint
~~~

Expected 11 focused cases and 275 total with the unchanged 264-case baseline. Every command exits 0, with all required phases passing, zero failures, errors, skips or type warnings. Dan supplies actual counts and IDs, warnings, exit statuses, sanitized failure details, checkpoint output, revision and fingerprints of uncommitted implementation/test files. Identify any environment failure separately. The coding agent reviews by inspection and hands off with **Awaiting Dan’s test results**. No agent executes tests, CI or verification scripts.

## 16. Expected results and gains

Dan can trace a dependent pair of writes from assignment through plan, calls, observations and final answer. Withholding one write prevents the second step. The result demonstrates loop control and scoped planning effects. Full terminal outcome mapping, the four-task demonstration, implementation of authentication code and independent verification of a software deliverable remain future work.

## 17. Acceptance criteria

- **A.** The real planning call and every later call use the correct counted request and budget admission. Verify L10-01–04 and inspect admission order.
- **B.** Only ready steps execute, verified progress reaches later requests, and final success requires all planned work. Verify L10-01, 06, 08, 10 and inspect the local step binding.
- **C.** Original visibility, fresh authorization, typed dispatch, real step-specific effects and scoped memory govern execution. Verify L10-01, 05, 07, 08, 10 and inspect the checkpoint verifier.
- **D.** Invalid, denied, cancelled and failed operations stop without unsafe replay. Verify L10-02–09 and inspect exception paths and irreversible budget use.
- **E.** Dan observes the exact checkpoint evidence in section 4 from the named command, L10-11 passes, all baseline IDs remain covered, and the full and supplemental checks pass for the reviewed files.

## 18. Completion checklist

- [ ] Dan places and approves this contract. Coding agent inspects checkout, applicable instructions and all relevant files. Before implementation, create only task_summary.md with the eleven AGENTS.md items: task/objective, observable functionality, sequence, existing files, new files, practices, exclusions, tests/commands/outcomes, acceptance, risks and deviations. Use exact paths and “None” as appropriate. End with **Awaiting Dan’s approval to implement this task.** End the turn.
- [ ] Dan separately approves the latest understanding report. Recheck the tree, implement only this task, write the tests, inspect all diffs and untracked files, protect unrelated changes, hand off commands and wait.
- [ ] Review Dan’s evidence against the exact candidate and criteria A–E. Create task_completed_summary.md with implementation summary, files, inspection versus Dan’s results, deviations and approvals, remaining issues and exactly one supported status from AGENTS.md. Missing required evidence precludes completion. Log qualifying failures under AGENTS.md. Stop after the report.
- [ ] Independent planner review, then Dan’s acceptance decision. Only with separate authorization update both module documents. Reconcile any missing prior outcomes against each relevant contract’s section 18, completion report and approval evidence. Preserve history. Ask Dan about unresolved gaps. Record the checkpoint evidence and Dan’s decision. Stop again.
- [ ] Dan must report a passing checkpoint before Task 11 can be issued. Acceptance or documentation of this task alone does not start another assignment.

## 19. Known constraints and assumptions

One sequential writer owns a run. The trusted verifier’s ability to attribute a fresh effect depends on the caller’s handler and evidence source. The checkpoint uses an isolated in-memory collection. Budget duration is checked on admission and does not interrupt an in-flight callback. The example’s counter is deterministic and its cost units are estimates. The request-instruction keyword, loop signature, success result and JSON field names are proposed here for contract approval. Escalate any material interface or scope discrepancy to Dan before dependent implementation.
