# Moonlight Module 02 — Independent capability review

**Independent verdict — Satisfied with gaps.**  
**Module decision — Dan approved Module 02 after the review.**

Module 02 delivers the offline planning workflow described in the [capability target](capability_target.md). The production runtime connects planning, dependency evaluation, scoped memory, authorization, budget admission, tool execution, effect verification and termination.

The checkpoint and all 19 demonstration scenarios matched the expected results. The review identified two regression-testing gaps and one contract limitation. Inspection found no confirmed permission bypass, unauthorized handler execution, false completion or automatic replay in the reviewed workflow.

## 1. Revision and verification evidence

The review compared the [locked checklist](checklist.md), [module completion summary](checklist_completion_summary.md) and [Task 12 completion report](task-12/task_completed_summary.md) with the implementation, tests, Dan’s transcripts and hosted CI evidence.

| Check | Result |
|---|---|
| Checkout at review | `main` at `1bea1a713b000cb23e5805cfee19310195f28e48` |
| Working tree at review | Clean, including untracked files |
| Reviewed implementation | `494f033600a476c67c759117a6819013defef5ec` |
| CI checkout | `0787b03659e2939df7f747a48ddc288dfb9c1a35` |
| Differences between reviewed implementation and local checkout | None under `src`, `tests`, `examples` or `scripts` |
| `uv run --no-sync python examples/module_02_agent.py checkpoint` | Dan reported the expected output and exit 0 |
| `uv run --no-sync python examples/module_02_agent.py demonstrate` | Dan reported all 19 scenarios and exit 0 |
| `./scripts/check.sh` | Dan reported four successful phases, exit 0 and 303 tests run with zero failures, errors or skips |
| Hosted CI | Independently confirmed 303 passing tests and four successful phases |
| Regression retention | All 293 Task 11 test methods retained, with exactly ten new Task 12 methods |
| Optional failure log | Absent |

The CI merge commit was unavailable in local Git. [GitHub’s comparison](https://github.com/danishshaikh06/Moonlight/compare/494f033600a476c67c759117a6819013defef5ec...0787b03659e2939df7f747a48ddc288dfb9c1a35) showed zero file differences from the reviewed implementation. The reviewer compared passing test identifiers in the [Task 12 job](https://github.com/danishshaikh06/Moonlight/actions/runs/52976170180/job/164023856418?pr=10) and [Task 11 job](https://github.com/danishshaikh06/Moonlight/actions/runs/52938142409/job/163897343340?pr=9).

[Check phases](../../../scripts/check.sh#L100-L108) include lint, formatting, types and tests. [Test discovery](../../../scripts/run_tests.py#L6-L37) includes integration tests and rejects empty discovery, count mismatches, skips, expected failures and unsuccessful runs. The independent review was read-only. The reviewer ran no tests and made no Git changes.

### Verifier merge and CI

- [CI run 53114056186, job 164474190652](https://github.com/danishshaikh06/Moonlight/actions/runs/53114056186/job/164474190652)
- Checkout SHA `144f21988c360d6c1f811f9b188bbe056223e985`
- `144f219 (HEAD -> main, origin/main) Merge pull request #13 from danishshaikh06/module-02-verifier`

## 2. Findings

### F1 — The integration tests can miss a broken demonstration dependency graph

**Medium severity · Test coverage**

[Plan definition](../../../examples/module_02_agent.py#L196-L202) · [Plan generation](../../../examples/module_02_agent.py#L337-L355) · [Effect verifier](../../../examples/module_02_agent.py#L513-L529) · [T12-01](../../../tests/integration/test_module_02_agent.py#L222-L231)

The example generates the plan from `_PLAN` and checks the selected step’s dependencies against that same definition. If a change removed `api` from the prerequisites of `review`, leaving only `ui`, success could still produce the same four records, completion order and counters. The missing-effect scenario would still prevent review because UI remains incomplete. The verifier would accept the changed dependency.

The current graph is correct. The production evaluator requires every declared prerequisite, and D04 tests both incomplete branches independently. The gap concerns the graph supplied by the demonstration.

**Smallest fix.** Parse the example’s actual planning response in an integration test and compare it with an independently specified graph. Require no prerequisites for design, design for both API and UI, and both API and UI for review.

### F2 — Incorrect reported token and cost totals can pass validation

**Low severity · Test coverage**

[Request reconciliation](../../../examples/module_02_agent.py#L560-L569) · [Report validator](../../../examples/module_02_agent.py#L598-L631) · [Integration accounting assertions](../../../tests/integration/test_module_02_agent.py#L216-L220) · [T12-09](../../../tests/integration/test_module_02_agent.py#L313-L338)

The successful row reports 13,097 tokens and 16,169 cost units. Changing those reported values together to 13,098 and 16,170 preserves the relationship checked by the validator and integration test.

The example correctly reconciles the runtime snapshot against captured requests before constructing the row. A reporting error introduced after that reconciliation could escape detection. T12-09 covers a missing row, an incorrect handler count and an incorrect write.

**Smallest fix.** Extend T12-09 with a case that changes tokens and cost units together. Validate the reported totals against independently retained request counts.

### F3 — Output reservations depend on the responder enforcing its allowance

**Medium severity · Contract limitation**

[Budget reservation](../../../src/moonlight/runtime/execution_budget.py#L100-L122) · [Model admission](../../../src/moonlight/runtime/agent_loop.py#L117-L132) · [JSON character limit](../../../src/moonlight/protocol/decision_json.py#L5-L28) · [Task 09 assumptions](task-09/task.md#L191)

The budget reserves the configured output allowance before each model call. The responder receives the request without an enforced output limit. A valid reply can exceed the reservation while remaining within the separate JSON character limit. The snapshot would still contain only the configured reservation.

Task 09 acknowledges reliance on trustworthy output limits. The implementation satisfies its reservation-based accounting contract. The runtime alone cannot guarantee a hard bound on actual generated tokens.

**Smallest fix.** Document the responder’s responsibility to enforce the configured output allowance in the runtime interface. Add a boundary test when an output-limited responder is introduced. Live-provider enforcement and production cost measurement remain outside Module 02.

## 3. Working result

The [working result](capability_target.md#L6-L10) asks for one bounded offline agent that plans a user authentication feature. Source paths in the tables are relative to [src/moonlight/](../../../src/moonlight/) unless otherwise specified. Example lines refer to [examples/module_02_agent.py](../../../examples/module_02_agent.py).

| Requirement | Status | Evidence |
|---|---|---|
| One offline `planning.planner` agent | Met | `agents/agent_registry.py:37–49`, `runtime/execution_context.py:45–59`. X07, T12-01 |
| Authentication planning assignment | Met | Example 175–180, 316–334. T12-01 |
| Obtain structured decomposition through a model call | Met | `runtime/agent_loop.py:134–154`. L10-01, T11-03 |
| Select only ready steps | Met | `runtime/agent_loop.py:157–168`, `runtime/dependency_evaluation.py:45–60`. D03–05, T12-06 |
| Execute authorized `create_task` calls | Met | `runtime/agent_loop.py:187–198`, `tools/tool_dispatcher.py:106–131`. L10-05, T12-04 |
| Use public observations in subsequent requests | Met | `runtime/short_term_memory.py:96–121`. L10-01, T12-01 |
| Verify actual task creation | Met | Example 497–529. L10-08, T11-12, T12-06 |
| Return a structured terminal outcome | Met | `runtime/agent_loop.py:56–73,215–236`. T11-01–18 |
| Compare progress, records, calls and budget | Met | Example 551–586. T12-01–08. See F2 |
| Preserve Module 01 single-turn behavior | Met | `runtime/tool_turn.py:32–80`, [U01–18](../../../tests/integration/test_tool_turn.py#L90-L445) |

Both commands call the production `run_agent_loop` at example lines 149–156 and 539–549. The responder supplies deterministic proposals. The example observes handler entries, writes, verifier entries, completed IDs, terminal reasons and budget snapshots during execution. It compares those observations with separate expectations before printing.

## 4. Architecture connections

The identifiers follow the [approved diagram](capability_target.md#L16-L54). The main runtime tests are [L10](../../../tests/runtime/test_agent_loop.py), [T11](../../../tests/runtime/test_agent_termination.py), [dependency evaluation](../../../tests/runtime/test_dependency_evaluation.py), [memory](../../../tests/runtime/test_long_term_memory.py) and [budgets](../../../tests/runtime/test_execution_budget.py).

| Connection | Status | Evidence |
|---|---|---|
| E → C — Assignment and trusted bindings | Met | Example 316–334, 440–449. X07, T12-01 |
| C → L — Scoped execution | Met | `runtime/execution_context.py:45–67`, example 539–549. X14, L10-10 |
| L → Q — Planning and selected-step requests | Met | `runtime/agent_loop.py:134–174`. L10-01 |
| K → H — Approved knowledge for the exact scope | Met | `runtime/long_term_memory.py:30–51`, `runtime/short_term_memory.py:97–101`. K03–05, K13 |
| H → Q — Progress and observations | Met | `runtime/short_term_memory.py:102–121`. L10-01, K12 |
| Q → B — Counted request and retained offer | Met | `protocol/model_request.py:101–129`, `runtime/agent_loop.py:112–128`. L10-01, L10-04 |
| B → M — Model admission | Met | `runtime/agent_loop.py:126–132`. T11-07–10 |
| M → P — Parse planning response | Met | `runtime/agent_loop.py:147–153`, `protocol/execution_plan.py:81–87`. L10-02, T11-03 |
| P → R — Validate plan and initialize readiness | Met | `protocol/execution_plan.py:57–78`, `runtime/short_term_memory.py:32–41`. L09–11, D03 |
| R → L — First ready step in plan order | Met | `runtime/agent_loop.py:157–161`. D02–05, T12-06 |
| M → D — Parse tagged action | Met | `runtime/agent_loop.py:177–185`, `protocol/agent_decision.py:57–66`. L10-06 |
| D → B — Admit tool proposal for the selected step | Met | `runtime/agent_loop.py:187–189`. L10-04, T11-09 |
| B → A — Original offer and fresh authorization | Met | `runtime/agent_loop.py:190–198`. L10-05, T11-11 |
| A → W — Authorized validated arguments | Met | `tools/tool_dispatcher.py:106–131`. T12-04, U10 |
| W → H — Actual outcome and verified effect | Met | `runtime/agent_loop.py:199–213`, `runtime/short_term_memory.py:53–78`. L10-08, T11-12 |
| H → R — Reevaluate verified completion | Met | `runtime/short_term_memory.py:65–78`. D04–05, T12-06 |
| D → T — Final or blocked proposal | Met | `runtime/agent_loop.py:182–185,224–232`. T11-01–06 |
| R → T — Incomplete prerequisites prevent completion | Met | `runtime/agent_loop.py:157–160,182–183`. D04, T11-05 |
| B → T — Five budget stop reasons | Met | `runtime/execution_budget.py:186–202`. B06–12, T11-09–10 |
| A → T — Tool rejection or failure | Met | `runtime/agent_loop.py:199–201`. T11-11, T12-04, T12-06 |
| P → T — Invalid plan | Met | `runtime/agent_loop.py:150–153`. T11-03, T12-03 |
| D → T — Invalid decision | Met | `runtime/agent_loop.py:178–181,224–227`. T11-04 |
| Q → T — Request overflow | Met | `protocol/model_request.py:122–129`, `runtime/agent_loop.py:120–123`. L10-03, T11-07 |
| L → T — Cancellation or dependency failure | Met | `runtime/agent_loop.py:233–236`. T11-13–15 |
| T → E — Report terminal evidence | Met | Example 397–423, 551–586. T12-01–08 |

All 26 diagram connections are present. The defensive `no_ready_step` branch was inspected only. A valid finite acyclic plan with consistent incomplete progress always has a ready step. [Task 11](task-11/task.md#L204) explicitly recognizes this limitation.

## 5. Checkpoint

Dan’s output matched the [checkpoint requirements](capability_target.md#L58-L70). [L10-11](../../../tests/integration/test_module_02_agent.py#L15-L49) invokes the command in a subprocess and compares its complete JSON with the expected records and counts.

| Requirement | Status | Evidence |
|---|---|---|
| Production loop invoked | Met | Example 149–156. L10-11 |
| Two-step dependent plan | Met | Example 78–93. L10-01 |
| `requirements` completed before `verification` | Met | Example 157–165. L10-11 |
| First public observation and verified progress reach the second action | Met | Example 107–121. L10-01 |
| Two matching records, “Define authentication requirements” and “Plan authentication verification” | Met | Example 64–77, 123–143. L10-11 |
| Four model calls | Met | Example 107–110, 157–172. L10-11 |
| Two handler calls | Met | Example 123–129, 157–172. L10-11 |
| Six admissions including planning | Met | Example 149–172. L10-04, L10-11 |
| Exit 0 | Met | Dan’s transcript and L10-11 |

## 6. Final demonstration

The [final target](capability_target.md#L72-L93) covers 19 scenarios. Counts are model entries / handler entries / verifier entries / admissions. E refers to the [example](../../../examples/module_02_agent.py) and IT to the [integration tests](../../../tests/integration/test_module_02_agent.py).

| Scenario | Status | Observed outcome | Counts | Evidence |
|---|---|---|---|---|
| `success` | Met | Completed, four verified writes, approved knowledge | 6/4/4/10 | E 358–394, 497–529. IT 222, T12-01 |
| `other_project` | Met | Request failed before action | 1/0/0/1 | E 450–456. IT 233, T12-02 |
| `unknown_prerequisite` | Met | Invalid plan | 1/0/0/1 | E 340–341. IT 236, T12-03 |
| `cycle` | Met | Invalid plan | 1/0/0/1 | E 342–343. IT 236, T12-03 |
| `early_final` | Met | Premature final, design retained | 3/1/1/4 | E 481–482. IT 240, T12-03 |
| `hidden` | Met | `TOOL_UNAVAILABLE` | 2/0/0/3 | E 477, 488–489. IT 250, T12-04 |
| `revoked` | Met | `TOOL_UNAVAILABLE` | 2/0/0/3 | E 488–489. IT 250, T12-04 |
| `invalid_arguments` | Met | `INVALID_ARGUMENTS` | 2/0/0/3 | E 493–495. IT 250, T12-04 |
| `malformed` | Met | Invalid decision | 2/0/0/2 | E 486–487. IT 259, T12-05 |
| `blocked` | Met | Model blocked | 2/0/0/2 | E 484–485. IT 259, T12-05 |
| `tool_failure` | Met | `TOOL_FAILED`, no write | 2/1/0/3 | E 502–503. IT 267, T12-06 |
| `missing_effect` | Met | Unverified UI, design and API retained | 4/3/3/7 | E 338, 504–505, 529. IT 276, T12-06 |
| `oversized` | Met | Request failed before admission | 0/0/0/0 | E 447–449. IT 286, T12-07 |
| `steps` | Met | Step budget exhausted | 2/0/0/2 | E 532–533. IT 289, T12-07 |
| `tokens` | Met | Token budget exhausted | 0/0/0/0 | E 534–535. IT 289, T12-07 |
| `cost` | Met | Cost budget exhausted | 0/0/0/0 | E 536–537. IT 289, T12-07 |
| `duration` | Met | Duration exhausted at admission | 1/0/0/1 | E 478–479. IT 289, T12-07 |
| `repetition` | Met | Repeated design proposal denied | 3/1/1/4 | E 491–492. IT 299, T12-07 |
| `cancelled` | Met | One surviving write, zero verified IDs | 2/1/0/3 | E 397–423, 507–510. IT 310, T12-08 |

Success produced `design`, `api`, `ui` and `review` in order. The four writes matched the [independent expected records](../../../tests/integration/test_module_02_agent.py#L74-L99). Only success saw the approved fact. T12-09 checks rejection of report mismatches and T12-10 checks usage errors and repeatability in a fresh process.

### Successful execution accounting

| Measurement | Expected or derived | Reported or reconciled |
|---|---:|---:|
| Completed steps | 4 | 4 |
| Written records | 4 | 4 |
| Model calls | 6 | 6 |
| Handler calls | 4 | 4 |
| Verifier calls | 4 | 4 |
| Admissions | 10 | 10 |
| Reserved output tokens | 3,072 | 3,072 |
| Input tokens implied by the report | 10,025 | 10,025 |
| Total reserved tokens | 13,097 | 13,097 |
| Estimated cost units | 16,169 | 16,169 |

Six output reservations of 512 account for 3,072 tokens. Subtracting those reservations from 13,097 leaves 10,025 input units. At one cost unit per input token and two per reserved output token, the total is 16,169. The example uses serialized character counts as an offline proxy.

## 7. Permissions, failures and limits

| Requirement | Status | Evidence |
|---|---|---|
| Responder changes cannot expand the original tool offer | Met | `runtime/agent_loop.py:124–130`. L10-05, T11-11 |
| Revocation after request construction prevents dispatch | Met | `runtime/agent_loop.py:190–196`. T12-04 |
| A later grant cannot expose a previously hidden tool | Met | `runtime/agent_loop.py:190–198`. L10-05 |
| Forged authority fields fail validation | Met | `tools/schemas.py:6–21`. T08, P08 |
| Foreign projects and agents cannot retrieve knowledge | Met | `runtime/long_term_memory.py:30–51`. K03–04, K13 |
| Acknowledgment alone cannot complete a step | Met | `runtime/agent_loop.py:203–213`. L10-08 |
| A stale record cannot count as a fresh write | Met | Example 28–31. L10-08, T11-12 |
| A wrong record cannot advance progress | Met | `runtime/agent_loop.py:203–213`. L10-08, T11-12 |
| Truthy non-boolean verifier responses fail | Met | `runtime/agent_loop.py:207–213`. T11-12 |
| A handler that writes and then raises stops without replay | Met | `tools/tool_dispatcher.py:124–131`. L10-07, T11-11 |
| Private handler output stays out of later requests | Met | `tools/tool_dispatcher.py:138–171`. J03, L10-01 |
| One budget covers model and tool calls | Met | `runtime/agent_loop.py:92,126,187`. B05, T11-09 |
| Repetition tracking survives intervening model calls | Met | `runtime/execution_budget.py:124–146,157–184`. B11, B18 |
| First budget denial remains visible | Met | `runtime/execution_budget.py:107–108,130–131,170–172`. B08 |
| Cancellation preserves charges without replay | Met | `runtime/agent_loop.py:233–234`. T11-14–15, T12-08 |
| Actual response stays within the reserved output allowance | Unverified | Responder assumption described in F3 |

## 8. Ownership gaps

The [ownership section](capability_target.md#L95-L105) identified two connections without an explicit owner before implementation. Task 10 delivered both, and Task 12 demonstrated them end to end.

| Requirement | Status | Evidence |
|---|---|---|
| Task 10 owns the initial counted, budgeted planning request | Met | `runtime/agent_loop.py:112–154`. L10-01, L10-04 |
| Task 10 supplies concrete effect evidence for the selected step | Met | `runtime/agent_loop.py:203–213`, example 131–143. L10-08 |
| Task 10 supplies a runnable checkpoint and integration test | Met | Example 34–172. L10-11 |
| Task 11 maps runtime events to terminal outcomes | Met | `runtime/agent_loop.py:36–73,146–236`. T11-01–18 |
| Task 11 prevents unsafe continuation and replay | Met | `runtime/agent_loop.py:175–236`. T11-05–15 |
| Task 12 integrates the four-step demonstration | Met | Example 426–595. T12-01–08 |
| Task 12 retains previous regression coverage | Met | IT 313–353, T12-09–10, U01–18 and the hosted test ID comparison |

## 9. Verification limits and exclusions

- The reviewer inspected code and existing execution evidence without running tests or mutation testing. The review cannot establish that every test detects every relevant regression. F1 and F2 describe specific changes that could pass the current assertions.
- The defensive `no_ready_step` path has no natural execution case under the validated plan invariants.
- Raw requests from Dan’s local run were unavailable for an independent recount. The reviewer inspected the reconciliation logic and checked the arithmetic of the reported totals.
- Actual output-token enforcement depends on the responder.

The target excludes implementing authentication, isolated workspace execution, running the feature’s software tests, independent review of that feature, delivering a diff for acceptance, durable recovery, live-provider behavior and production cost measurement. These exclusions do not count against Module 02.

## 10. Final verdict and decision

| Review area | Assessment |
|---|---|
| Working result | Met |
| Architecture connections | 26 of 26 present |
| Checkpoint | Met |
| Final demonstration | 19 of 19 scenarios matched |
| Original ownership gaps | Both resolved |
| Regression retention | Confirmed |
| Confirmed runtime permission bypasses | None found |
| Regression-testing gaps | Two |
| Contract limitations identified | One |

**Satisfied with gaps.** Module 02 delivers a bounded single-agent runtime that can plan work, execute authorized tools, verify planning effects and stop with inspectable evidence. The reviewer recommended accepting the offline capability, recording F1 and F2 as test improvements and carrying F3 forward to responder integration.

**Dan approved Module 02.** This decision applies to Module 02 only. Progression to Module 03 requires separate authorization.

## Follow-up 2027-01-01

[PR #14](https://github.com/danishshaikh06/Moonlight/pull/14) merged [fix commit `eefb127`](https://github.com/danishshaikh06/Moonlight/commit/eefb127b61ad2852a4c465946facfb149592112f) into `main` at [`2cfeae6`](https://github.com/danishshaikh06/Moonlight/commit/2cfeae6d69b4802cd3dfbb4d096a388c02e2359b). [CI run 53126527338](https://github.com/danishshaikh06/Moonlight/actions/runs/53126527338/job/164513263813) passed all four phases at `27a8b3697e3709d26b91a4934b938e70911075bf`. All 306 tests passed, including the 303 baseline tests and F1–F3. The tested implementation matched the merged files.

| ID | Result | Evidence |
|---|---|---|
| F1 | Fixed | [F1](../../../tests/integration/test_module_02_agent.py#L321-L331) parses the success reply and compares every prerequisite with independent expectations. Removing either review dependency fails the assertion even if execution order stays unchanged. |
| F2 | Fixed | The [validator](../../../examples/module_02_agent.py#L634-L681) recalculates both totals from admitted request lengths and the output allowance. [T12-09](../../../tests/integration/test_module_02_agent.py#L421-L471) increments both totals together and requires exit 1, empty stdout and a fixed diagnostic. |
| F3 | Fixed for offline replies | Both [checkpoint](../../../examples/module_02_agent.py#L166) and [demonstration](../../../examples/module_02_agent.py#L566) enforce the configured character allowance. [F3](../../../tests/integration/test_module_02_agent.py#L350-L419) accepts 600 characters and rejects 601 before parsing, retaining both admissions. [Live adapters remain responsible for provider token limits](../../../src/moonlight/runtime/agent_loop.py#L87-L96). |
