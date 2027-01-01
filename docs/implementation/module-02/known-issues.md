# Module 02 — Known issues

## Reviewed commit and verification limits

The reviewed implementation was `494f033600a476c67c759117a6819013defef5ec`. The verifier merge at `144f21988c360d6c1f811f9b188bbe056223e985` had identical files under `src`, `tests`, `examples` and `scripts`.

The reviewer inspected the code and existing results without running tests or mutation checks. Raw requests were unavailable for an independent token recount. Actual output-token enforcement remains unverified. The defensive `no_ready_step` branch was inspected only because a valid acyclic plan with consistent incomplete progress always has a ready step.

## Requirements affected

| Requirement | Status | Evidence |
|---|---|---|
| The demonstration requires both API and UI before review | Met | [Current plan](../../../examples/module_02_agent.py#L196-L202) and [D04](../../../tests/runtime/test_dependency_evaluation.py#L106-L113) |
| Integration tests independently detect a missing prerequisite in the demonstration plan | Closed, PR #14 | [Plan generator](../../../examples/module_02_agent.py#L337-L355) and [verifier](../../../examples/module_02_agent.py#L513-L529) share the same definition. [T12-01](../../../tests/integration/test_module_02_agent.py#L222-L231) checks the resulting order. |
| The budget reserves the configured output allowance | Met | [Model admission](../../../src/moonlight/runtime/execution_budget.py#L100-L122) |
| Actual generated output stays within that allowance | Closed, PR #14 | [Responder call](../../../src/moonlight/runtime/agent_loop.py#L117-L132) and [Task 09 assumptions](task-09/task.md#L191) |
| Report validation detects matching errors in token and cost totals | Closed, PR #14 | [Report validator](../../../examples/module_02_agent.py#L598-L631), [accounting assertions](../../../tests/integration/test_module_02_agent.py#L216-L220) and [T12-09](../../../tests/integration/test_module_02_agent.py#L313-L338) |

## Findings

### F1 — Medium — A missing prerequisite can escape integration tests

**Scenario** — Removing `api` from the prerequisites of `review` can leave the successful execution order unchanged. The missing-effect scenario still blocks review because UI remains incomplete.

**Impact** — The demonstration could pass with an incorrect dependency graph because both plan generation and verification use `_PLAN`.

**Smallest fix** — Parse the example’s planning response in an integration test and compare it with an independent expectation. Design has no prerequisites, API and UI each require design, and review requires both API and UI.

### F3 — Medium — Output reservations depend on responder enforcement

**Scenario** — A responder can return a valid reply that exceeds the reserved output allowance while staying within the [JSON character limit](../../../src/moonlight/protocol/decision_json.py#L5-L28).

**Impact** — The budget records the configured reservation. Actual generated output can exceed that amount. This limits what consumers can infer from the snapshot under Task 09’s reservation-based contract.

**Smallest fix** — Document the responder’s responsibility to enforce the allowance in the runtime interface. Add a boundary test when an output-limited responder is introduced.

### F2 — Low — Token and cost totals can change together undetected

**Scenario** — Changing the successful row from 13,097 tokens and 16,169 cost units to 13,098 and 16,170 preserves the relationship checked by the validator and integration tests.

**Impact** — A reporting error introduced after [request reconciliation](../../../examples/module_02_agent.py#L560-L569) could pass validation.

**Smallest fix** — Compare the final row with independently retained request counts. Extend T12-09 to change both totals together and require validation to fail.

## Verdict

**Satisfied with gaps.**
