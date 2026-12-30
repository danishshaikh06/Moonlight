# Moonlight · Module 02 · Task 09 — Execution Budgets and Stop Conditions

**PROPOSED · Contract revision 1 · 30 December 2026**

## 1. Task overview

Agent Fundamentals, Task 09 of 12 under locked revision 1. Depends on accepted Tasks 03, 07 and 08. Dan’s approval of this contract permits the coding agent to write the understanding report only. Implementation requires separate approval.

Inspected clean local main at `f3de1ea9fb28b6d94000028c0c54fb40cdd6c380`. Both module records document Task 08 acceptance. The three Task 08 Python blobs match its report. Its 246 passing tests are historical evidence. No cumulative budget component, Task 09 directory, nested rulebook or failure log was present.

## 2. Objective and purpose

A sequence of requests can fit every individual context window while exhausting a run’s allowance. Give the future agent loop a single decision immediately before each model call and tool attempt. A denied action must never reach the responder or dispatcher. Make the reason and cumulative charges inspectable even after memory evicts earlier attempts.

## 3. Scope of implementation

Add one synchronous, in-process budget object per trusted execution, immutable configuration and snapshots, and one unittest module. Cover action count, total reserved tokens, estimated model cost, elapsed duration and consecutive identical tool attempts. Demonstrate use with real memory, decision parsing and dispatch in tests. Task 10 owns production loop wiring. Task 11 owns terminal outcomes and failure handling.

## 4. What to do

For a sign-in assignment, count the entire request including approved facts and recent observations. Reserve input plus maximum output before invoking the responder. Check again before a proposed tool call. Show that an exhausted limit prevents further work, including a tool proposed by the last affordable response. Preserve earlier charges if a call fails. A second run starts independently.

## 5. How to do it

1. Read AGENTS.md, this complete approved contract, applicable directory rules and Section 7 evidence. Inspect status, untracked files and staged and unstaged diffs read-only, excluding the reserved planner file per AGENTS.md. Protect existing edits. Pause for conflicting rules or material differences.
2. Write only the Section 8 understanding report using AGENTS.md’s eleven items covering objective, behavior, sequence, exact existing and new paths with reasons, practices, exclusions, test plan and commands, expected acceptance, concerns and deviations. Use None where appropriate. End with **Awaiting Dan’s approval to implement this task.** End the turn. Repeat this stop after any revision.
3. After Dan’s separate approval, recheck the checkout. Define the Section 11 types, validate configuration and capture the initial clock reading. Keep mutable state private to one instance.
4. Implement shared admission checks in Section 13 order, staging changes before committing. Implement model reservation and tool comparison. Document the caller’s obligations, units, stop precedence and example calculation.
5. Write Section 15 tests. Review every new file and diff, including untracked content. Compare the candidate with Sections 8 and 17, then follow Section 18.

## 6. What NOT to do

- No agent loop, terminal state machine, scheduling, cancellation controller, retry, refund, reset, persistent ledger, global registry or automatic promotion of facts.
- Do not alter request shape, token counting, plan readiness, memory retention, permission checks, legacy single-turn behavior or tool results. Never infer usage from retained history.
- No live services, prices fetched at runtime, handler billing, provider SDK, CLI changes, exports, new dependencies, configuration, CI edits or unrelated cleanup. No production calls or agent-run tests.

## 7. Existing files and components to inspect

All paths are repository-relative. Read only except for separately gated records in Section 8.

| Paths | Relevant behavior |
|---|---|
| `AGENTS.md`, `docs/implementation/module-02/checklist.md`, `docs/implementation/module-02/checklist_completion_summary.md` | Authority, scope and recorded decisions |
| Under `docs/implementation/module-02/`, read `task.md` and `task_completed_summary.md` in each of `task-03/`, `task-07/`, `task-08/` | Per-request limits, single writer, eviction, opt-in recall and historical verification. Earlier paths predate package moves |
| `src/moonlight/runtime/execution_context.py`, `src/moonlight/protocol/model_request.py` | AgentExecutionContext, get_grants, ModelRequest and build_model_request. The builder validates the counter result and returns only the request |
| `src/moonlight/runtime/short_term_memory.py`, `src/moonlight/runtime/long_term_memory.py`, `src/moonlight/protocol/execution_plan.py` | ShortTermMemory.build_request and record_tool, LongTermMemory.remember and recall, parse_execution_plan |
| `src/moonlight/protocol/agent_decision.py`, `src/moonlight/protocol/decision_json.py` | parse_agent_decision, ToolDecision and bounded unique-key JSON with finite numbers |
| `src/moonlight/runtime/tool_turn.py`, `src/moonlight/tools/tool_dispatcher.py`, `src/moonlight/tools/schemas.py` | Legacy untagged turn, original offer, fresh grants, dispatch_tool_result and CreateTaskArgs |
| `tests/runtime/test_execution_context.py`, `tests/runtime/test_short_term_memory.py`, `tests/runtime/test_long_term_memory.py`, `tests/protocol/test_agent_decision.py`, `tests/integration/test_tool_turn.py` | Existing fixtures, typed negative cases and real dispatch conventions |
| `.python-version`, `pyproject.toml`, `uv.lock`, `scripts/check.sh`, `scripts/run_tests.py`, `.github/workflows/ci.yml` | Pins, discovery, checks and tested checkout identity |

## 8. Files expected to be created or modified

Root `/home/danish/projects/Multi-Agent-System/moonlight`. Paths below are relative to it. Only the task directory is new. Existing Python packages already have initializers. No existing application or test modifications, moves or deletions.

| Order and path | Folder, owner and action | Responsibility and verification |
|---|---|---|
| 0 · `docs/implementation/module-02/task-09/task.md` | **NEW FOLDER** `docs/implementation/module-02/task-09/` under existing module. Dan creates it and places the planner’s contract | One assignment derived from the locked list. Dan reviews and approves the revision |
| 1 · `docs/implementation/module-02/task-09/task_summary.md` | Reuse placed folder. Coding agent creates after contract approval | Understanding and file plan for planner review and Dan’s separate decision |
| 2 · `src/moonlight/runtime/execution_budget.py` | Existing folder. Coding agent creates after implementation approval | Section 11 types and admission methods using execution context and parsed proposals. Future loop consumer. Verified by next row |
| 3 · `tests/runtime/test_execution_budget.py` | Existing folder. Coding agent creates | ExecutionBudgetTests, controlled clock and callback fixtures exercise the public API and existing runtime. Dan verifies B01–B18 |
| 4 · `docs/failure-log.md` | Existing docs folder. Coding agent creates or appends only for a qualifying AGENTS.md §12 failure at reporting time | Record date, task, failure, confirmed or suspected cause, fix or open status and prevention once per cause. Review against evidence |
| 5 · `docs/implementation/module-02/task-09/task_completed_summary.md` | Reuse task folder. Coding agent creates after evidence review or concrete blocker | Map candidate and Dan’s evidence to A–E for independent review |
| 6 · `docs/implementation/module-02/checklist.md` | Existing folder. Coding agent updates only after Section 18 gates | Preserve sequence and append verified decision history. Planner checks against report and approvals |
| 6 · `docs/implementation/module-02/checklist_completion_summary.md` | Existing folder. Same gate and owner | Record capability, files, evidence, limitations and acceptance. Cross-check both records |

## 9. Architectural requirements

**Proposed for Dan’s approval.** Count one step per model invocation and one per tool dispatch attempt. A model followed by a tool costs two steps. This gives a hard bound on external attempts even when the final response proposes another action. Plan steps can require several attempts. Local request construction, parsing, final or blocked text processing and memory writes consume no additional steps.

Reserve the full output allowance because the responder returns text without trusted usage metadata. This can stop a run early but avoids relying on self-reported usage or later reconciliation. Use integer rates in one application-defined unit, such as nanodollars per token. Rate configuration can change between runs. Replacing this policy later requires no storage migration.

Keep the runtime dependency directed toward existing context and protocol types. Use a single trusted, sequential, non-reentrant caller. Immediately before each call it must check the matching admission result and proceed once only on None. It owns correct pairing of requests, proposals, execution and budget. An admission spends capacity even if the caller abandons the call. Each invocation is a distinct attempt.

Use elapsed integer nanoseconds to avoid civil clock changes and floating point rounding. Keep only one private SHA-256 digest for comparison across model turns. Sorted compact JSON makes object key ordering irrelevant while keeping arrays ordered. This avoids retaining raw arguments or an unbounded history. Temporary work scales with one parser-bounded proposal. [Python 3.11 time](https://docs.python.org/3.11/library/time.html#time.monotonic_ns) · [JSON encoding](https://docs.python.org/3.11/library/json.html#json.dumps) · [Hash constructors](https://docs.python.org/3.11/library/hashlib.html#hash-algorithms)

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- Keep one shared check order and focused typed methods. Use descriptive unit-bearing names and fixed reasons.
- Reuse the trusted context, parser and memory interfaces. Keep execution callbacks outside the budget.
- Explain irreversible reservation and streak semantics in docstrings. Preserve import direction and existing packaging.
- Validate before committing. Expose immutable snapshots and safe diagnostics. Keep raw proposals out of retained state.
- Exercise real boundaries with deterministic clocks and offline fixtures. Preserve every existing assertion and check.
- Protect existing work, inspect all new content and stop for Dan’s approval of any material scope, dependency or interface change. Report unrelated defects separately.

## 11. Required inputs and outputs

Public Python surface in the new runtime module. Both data records are frozen keyword-only dataclasses. All listed fields are required. Method signatures omit self.

| Symbol | Contract |
|---|---|
| `BudgetLimits` | Exact int fields in order `max_steps`, `max_tokens`, `max_cost_units`, `max_duration_ns`, `max_consecutive_tool_calls`, `input_cost_per_token`, `output_cost_per_token`. First five positive, rates nonnegative, including zero for offline use |
| `StopReason` | Literal union of `"duration"`, `"steps"`, `"tokens"`, `"cost"`, `"repetition"` |
| `BudgetSnapshot` | `steps: int`, `tokens: int`, `cost_units: int`, `consecutive_tool_calls: int`, `stop_reason: StopReason \| None`. Initially four zeros and None |
| `ExecutionBudget(*, execution: AgentExecutionContext, limits: BudgetLimits, clock_ns: Callable[[], int] = time.monotonic_ns)` | Bind limits and run’s validated output reserve once. Capture start once. No grants, requests or actions |
| `snapshot` | Read-only BudgetSnapshot property. Stable previous values. Reading never samples time or triggers a stop |
| `admit_model(*, input_tokens: int) -> StopReason \| None` | Positive exact count from the successfully built request. Charge one step, input plus bound reserve, and input × input rate plus reserve × output rate |
| `admit_tool(*, decision: ToolDecision) -> StopReason \| None` | Unmodified result of parse_agent_decision narrowed to ToolDecision. Charge one step and update streak. No added model tokens or cost |

Example with reserve 20, input 30 and rates 2 and 5 consumes 50 tokens and 160 cost units. With max_tokens 50 and otherwise ample limits this model call succeeds. Its proposed tool gets `"tokens"`. The snapshot then shows (1, 50, 160, 0, "tokens").

For tool identity encode the pair [decision.name, decision.arguments] with json.dumps using sort_keys=True, ensure_ascii=True, separators=(",", ":"), allow_nan=False. Hash ASCII bytes and compare digest bytes privately. Equal names and nested objects with reordered keys match. Changes to name, case, string content, list order or encoded numeric representation start a new streak at one. Model admissions preserve the streak. At most N consecutive matching tool admissions are allowed. The next matching proposal stops the run. A different tool identity is still eligible at N. No plan ID or outcome contributes to equality.

## 12. Dependencies and integration requirements

Use managed Python 3.11.18, uv 0.14.0, locked Pydantic 2.14.4, Ruff 0.17.8 and basedpyright 1.40.3. Existing NumPy dependency is unused here. Use standard library time, JSON and hashing. No setup change, database, migration, network service or new environment variable. Rollback before loop adoption is confined to the two new Python files under Dan’s version-control authority.

In the integration tests wrap the trusted count callback to capture its single result for the exact complete ShortTermMemory.build_request candidate. Only after successful return pass that count to admit_model. Preserve the original advertised names before exposing the request. Parse the response once. For an advertised tool, check admit_tool immediately before dispatch with current grants using dispatch_tool_result. Keep all production orchestration outside this assignment. Never insert accounting into the counter, which runs before window validation.

## 13. Error handling requirements

1. Validate limits in declaration order, type then range per field. Reject bool, subclasses and coercion. Use TypeError or ValueError respectively with `Invalid budget limit`. Normal missing, extra or positional argument errors follow Python binding.
2. At construction check exact AgentExecutionContext, exact BudgetLimits, callable clock, then initial sample. Wrong bindings raise TypeError with `Expected AgentExecutionContext`, `Expected BudgetLimits` or `Invalid budget clock` respectively.
3. For either method return any latched reason immediately, before inspecting supplied values or sampling time. Otherwise validate exact positive int count (TypeError or ValueError, `Invalid input tokens`) or exact ToolDecision (TypeError, `Expected ToolDecision`). Prepare tool identity before time sampling. Map encoding TypeError, ValueError, OverflowError or RecursionError to ValueError with `Invalid tool identity` from None. Trusted callers must supply parser-produced proposals.
4. Sample once per valid active attempt. Require exact int (TypeError, `Invalid clock reading`). Arbitrary origin is valid. A decrease from the previous valid reading raises ValueError with the same message. Equal readings are valid. Propagate clock exceptions and cancellation unchanged. On errors make no charge, streak change, clock advancement in stored state or stop decision. Caller must abort on errors. No retry.
5. First applicable reason wins. Test elapsed ≥ duration, then steps ≥ max_steps, then tokens already at cap or projected above cap, then cost already at cap or projected above cap, then proposed tool streak above cap. Include zero increments for tools. A projected overrun permanently denies even a later cheaper proposal.
6. On denial latch only the reason. Preserve usage and prior streak. On success commit the single charge and applicable identity, remember the reading and return None. Exact resource fit succeeds and the next admission detects exhaustion. The snapshot’s reason records the first denial. Never revoke already issued work or refund errors, denials from dispatch, malformed replies or cancellation.

## 14. Security requirements

Only application code selects limits, rates, clock, counter, execution and handler bindings. Budget success conveys capacity alone. Preserve scope, advertised names, fresh permissions, schema validation and independent completion verification. Treat proposal text as untrusted data. Never log, return or embed arguments, digests, facts, IDs, handler data or callback details in budget-generated errors, snapshots, repr or prompts. Caller owns sanitization of propagated exceptions. No private argument retention, model-supplied prices, dynamic execution or secrets in fixtures.

## 15. Testing instructions

Coding agent writes exactly 18 discoverable unittest methods named test_b01_… through test_b18_… with subtests for variations. Dan alone runs them. Use IsolatedAsyncioTestCase where needed. Unless varied, use fresh executions with window 100, reserve 20, input 30, rates 2 and 5, caps 100 steps, 10,000 tokens, 100,000 cost units, duration 100 ns, streak 2, clock fixed at 1,000. A and B tool inputs below are distinct tagged proposals parsed through the real parser. Assert complete snapshots, reason, callback order and counts where relevant. Every error preserves prior state and every denial prevents the guarded call.

| ID · criterion | Setup and steps | Required observation |
|---|---|---|
| B01 · A | Construct two budgets for distinct runs sharing limits. Admit model and tool A only on first. Try mutating limits and snapshots | Frozen records, old snapshot stable, first (2,50,160,1,None), second empty, no permission reads |
| B02 · A | For each limit try bool, int subclass, float, None, negative and zero. Try missing and extra fields, simultaneous errors, unit caps and zero rates | Section 13 order and exceptions. Only rates accept zero. Valid minima construct |
| B03 · A | Pass positional arguments, wrong execution and limits including subclasses, noncallable clock and combined invalid bindings | Binding or ordered TypeErrors before sampling. Valid construction samples exactly once |
| B04 · A,B | Try bool, int subclass, None, float, zero and negative counts, then 30 twice | Type then range failures without clock reads. Two successes total (2,100,320,0,None) |
| B05 · B | Set step cap 2. Admit model and A, then try another model. Repeat with cap 1 and tool second | Last permitted action succeeds. Next gets steps with no extra charge |
| B06 · B | Token caps 49, 50 and 99. Try model, then tool at exact cap or second model at 99 | First denied at 49, exact example in Section 11, second model denied at 99. All yield tokens on denial |
| B07 · B | Cost caps 159, 160 and 319 with same sequence as B06. Repeat with both rates zero and with rates above 2**53 and ample cap | Cost boundaries exact, free calls consume steps and tokens, large products exact |
| B08 · B | Force projected token and cost overrun together. Reach all three numeric caps then try A at elapsed 99 and separately 100. After denial pass invalid values and a raising clock | Tokens precedes cost, steps wins at 99, duration at 100. Same latched reason without reads or validation |
| B09 · B | Start at −10. Repeat reading, advance to 89 then 90. Separately jump beyond deadline before first model | Equal and 99 elapsed succeed, 100 and later deny with duration. Snapshot reads never poll |
| B10 · A,B | Try bool and float at start and during use. Advance then regress above start but below last sample. Inject exception and CancelledError | Exact errors or original exception identity, no retry, unchanged prior snapshot |
| B11 · C | Admit A, model, equivalent A with reordered nested keys and escaped text, model, A again | Streak 1 then 2 survives models. Third A yields repetition, four steps, no third tool |
| B12 · C | With streak cap 1 vary name, case, value, list order and 1 versus 1.0 separately. Exercise A,B,A,A | Changed identity starts at one. Only final consecutive match denied |
| B13 · A,C | Pass dict, parsed final and blocked decisions and subclass. For encoding failure mutate a parsed fixture to contain NaN. Use a synthetic private marker in valid A | Section 13 exceptions before sampling. No marker in generated diagnostics, repr or snapshots. Original valid input unchanged |
| B14 · B,D | Build real memory request with approved sign-in fact and recorded observation. Inspect counter input, return 80 then 81. Separately raise in counter | One read then one count per build. Exact fit charged 100 tokens and 260 units. Window failure and callback error consume nothing and never reach responder |
| B15 · B,D | Guard an offline responder returning advertised valid create_task with step cap 1. Parse and check tool. Try another responder | One response, steps refusal, zero dispatches and handler calls. No attempt recorded in memory |
| B16 · C,D | With cap 1 for repeats, guard two model calls proposing same valid create_task. Revoke tasks:create after first offer before dispatch, restore for second build | First dispatch returns TOOL_UNAVAILABLE, zero handler calls. Second tool denied for repetition before dispatch. Three steps and two model charges |
| B17 · B,C,D | On independent runs admit model then simulate malformed reply, responder error and cancellation. Separately admit valid tool and drive failing real handler | Preserve charges, no retries. One step for each model-only case, two steps and streak one for TOOL_FAILED |
| B18 · B,C,D,E | Set streak cap 17. For one ready design step perform 17 guarded model and identical tool pairs using real dispatch with successful in-memory handler and completed=False. Admit model 18 and try same tool | Only 16 records retained. Repetition blocks dispatch 18. Exactly 17 handler calls, 35 steps, 900 tokens, 2,880 units, streak 17. Progress remains ready |

Inspect default clock binding, private retention, unchanged legacy entry points, import direction and absence of hidden calls. Use narrow typed negative fixtures without suppressions. No sleeps, live billing, database, concurrent writer or provider accuracy tests apply.

**Dan’s verification** from the Section 8 root in Bash with uv 0.14.0 and access to the managed Python pin and locked packages. Run the full check first for environment setup.

```bash
git rev-parse HEAD
git status --short -- . ':(exclude)PLANNER.md'
git hash-object src/moonlight/runtime/execution_budget.py tests/runtime/test_execution_budget.py
./scripts/check.sh
echo $?
uv run --no-sync python -m unittest -v tests.runtime.test_execution_budget
echo $?
```

Expect setup and all four phases passing, zero type warnings, 264 discovered and run including all 246 baseline IDs and 18 focused passes. Both check exits must be 0. Require zero failures, errors, skips, expected failures, unexpected successes and discovery errors. Reconcile discrepancies by ID. Request actual commands, phase results, exits, counts, warnings, sanitized failures, revision, tree differences and both blob IDs in order. Match applicable Dan-triggered CI to run link, tested checkout including PR merge SHA, file identities and regression IDs. Agents never launch checks or CI. Distinguish environment, test and product failures. Formatting or corrections invalidate earlier evidence for affected files. Supply rerun instructions.

## 16. Expected results and gains

The caller can explain why work stopped and prove the next call was withheld even after memory eviction. This gives Task 10 a deterministic control point. Production iteration, terminal reporting, integrated authentication demonstration, workspace execution and independent deliverable verification remain outstanding.

## 17. Acceptance criteria

| ID | Pass condition | Evidence |
|---|---|---|
| A | Strict configuration, isolated mutable state, immutable observations and atomic validation failures | B01–B04, B10, B13 and source inspection |
| B | Exact cumulative reservations, elapsed checks, deterministic priority, irreversible charges and stable first denial | B04–B10, B14–B15, B17–B18 |
| C | Bounded private identity, canonical comparison, consecutive streaks independent of model calls, outcomes and eviction | B11–B13, B16–B18 and retention inspection |
| D | Complete request counted once, independent authorization preserved, denied work withheld and failures charged | B14–B18 and Section 14 review |
| E | Approved files and decisions only, stable interfaces, all focused and regression evidence matches candidate | B18, Sections 8 and 15, reviewed diff and applicable CI |

## 18. Completion checklist

- [ ] Dan approves this revision. Coding agent creates only `docs/implementation/module-02/task-09/task_summary.md` and stops. Planner reviews. Dan separately approves implementation against the latest summary.
- [ ] Recheck checkout, implement only the two Python files, inspect tracked and untracked changes, record identities and pause on material deviations.
- [ ] Give Dan Section 15 commands and evidence request. Say **Awaiting Dan’s test results** and stop.
- [ ] Match Dan’s results to A–E. Apply AGENTS.md §12 at reporting or blocker time only for qualifying failures.
- [ ] After review or for a concrete blocker create `docs/implementation/module-02/task-09/task_completed_summary.md`. Include implementation summary, every file action and purpose, criterion-level verification separating inspection from Dan’s results, commands, revision, edge cases, security, regressions, deviations and approvals, remaining issues and one status. Use None where applicable.
- [ ] Choose COMPLETED for full evidence, COMPLETED WITH KNOWN ISSUES for verified mandatory criteria with nonblocking issues, BLOCKED for missing prerequisites or evidence, FAILED for confirmed mandatory failure. Missing or skipped required checks preclude completion. Stop after the report.
- [ ] Wait for independent planner review, Dan’s acceptance and separate documentation authorization. Only then may the coding agent update both `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md`.
- [ ] Recover missing prior outcomes from each relevant Section 18, completion report and approval evidence. Clarify gaps with Dan before recording affected outcomes. Preserve history and locked order. Record verified results, limitations and approvals. Stop after both updates. Wait for Dan’s next instruction.

## 19. Known constraints and assumptions

Approval covers the proposed two-step model/tool pair, full output reservation, integer rates, inclusive exact fit, permanent first refusal and consecutive tool identity across the run. A final response may still be processed locally after using the last allowance. The clock limits admission only. In-flight operations can finish later. Different arguments can evade repetition detection, so global caps still apply. Estimated usage depends on trustworthy counting, output limits and prices. Process exit loses state. The caller owns one budget per run, sequential access and immediate use. If hard interruption, billing reconciliation, shared writers or durable recovery becomes necessary, pause and present the smallest scope change for Dan’s decision.
