# Module 02 capability target · PROPOSED

**Target file** `docs/implementation/module-02/capability_target.md`  
**Baseline** `main` at `6e43414414315ca9e223489c167ad2d5cd959c8d`, clean working tree. The target file is empty. Module 02 is locked at revision 1 with 12 tasks. Dan accepted Task 09, and its record reports 264 passing tests. Those results cover the components through Task 09. The multi-turn demonstration is still to be built. [Locked checklist](/home/danish/projects/Multi-Agent-System/moonlight/docs/implementation/module-02/checklist.md) · [Module 02 progress record](/home/danish/projects/Multi-Agent-System/moonlight/docs/implementation/module-02/checklist_completion_summary.md)

## Working result

Dan can give one offline `planning.planner` agent the assignment **“Plan a user authentication feature”** and inspect the planning tasks it actually created in memory. The agent obtains a structured decomposition, selects steps whose prerequisites are complete, makes authorized `create_task` calls, uses their public observations in subsequent decisions, and stops with a structured outcome. Dan can compare that outcome with the handler’s records and the run’s budget.

Module 01 supplied the request builder, tool schema and registry, authorization and dispatch, public result serializer, and an integrated single tool turn. Module 02 adds the run identity, plan, dependency evaluation, memory and cumulative limits. The existing single-turn entry point obtains its own response and accepts an untagged tool envelope. The proposed loop consumes one tagged decision per response and reuses the underlying tool facilities. Calling the old turn after receiving a tagged decision would ask the model twice for one action. Its existing integration test remains the regression check for the original behavior. [Module 01 closeout](/home/danish/projects/Multi-Agent-System/moonlight/docs/implementation/module-01/checklist_completion_summary.md) · [Single tool turn](/home/danish/projects/Multi-Agent-System/moonlight/src/moonlight/runtime/tool_turn.py) · [Tagged decisions](/home/danish/projects/Multi-Agent-System/moonlight/src/moonlight/protocol/agent_decision.py)

## Architecture and flow

Paths inside the diagram are relative to `src/moonlight/` unless they begin with `examples/` or `tests/`. **PLANNED** marks a proposed component or connection. The demonstration uses a deterministic model responder and a real in-memory `create_task` handler whose writes Dan can inspect. The scripts call the same runtime and contain no second implementation of the loop.

```mermaid
flowchart TD
    E["M02 PLANNED · checkpoint and final demonstration<br/>examples/module_02_agent.py<br/>tests/integration/test_module_02_agent.py"]
    C["M02 · agents/agent_registry.py, agents/agent_permissions.py<br/>runtime/execution_context.py"]
    L["M02 T10 PLANNED · sequential loop<br/>runtime/agent_loop.py"]
    Q["M01 · protocol/model_request.py<br/>tools/tool_registry.py, tools/schemas.py"]
    B["M02 · runtime/execution_budget.py"]
    M["Deterministic model responder in example"]
    P["M02 · protocol/execution_plan.py<br/>M01/M02 shared decoder · protocol/decision_json.py"]
    R["M02 · runtime/dependency_evaluation.py"]
    K["M02 · runtime/long_term_memory.py"]
    H["M02 · runtime/short_term_memory.py"]
    D["M02 · protocol/agent_decision.py"]
    A["M02 T10 PLANNED · check original offer and fresh grants<br/>M01 · tools/tool_dispatcher.py"]
    W["PLANNED · trusted in-memory handler and effect check<br/>examples/module_02_agent.py"]
    T["M02 T11 PLANNED · terminal outcome at loop boundary<br/>runtime/agent_loop.py"]
    E -->|assignment and trusted bindings| C -->|scoped execution| L
    L -->|planning request or selected ready step| Q
    K -->|approved facts for exact project and agent| H
    H -->|verified progress and recent public observations| Q
    Q -->|complete counted request and original offer| B
    B -->|model admitted| M
    M -->|plan response| P -->|validated plan| R
    R -->|ready step in plan order| L
    M -->|action response| D
    D -->|tool proposal bound to selected step| B
    B -->|tool admitted| A -->|authorized validated arguments| W
    W -->|actual outcome and independently checked effect| H
    H -->|verified completed IDs| R
    D -->|final or blocked proposal| T
    R -->|unfinished prerequisites prevent completion| T
    B -->|steps, tokens, cost, duration or repetition stop| T
    A -->|unavailable, invalid arguments or tool failure| T
    P -->|invalid plan| T
    D -->|invalid decision| T
    Q -->|request exceeds context window| T
    L -->|cancellation or trusted dependency failure| T
    T -->|completed, blocked, cancelled, failed or budget exhausted| E
```

A step ID belongs to the trusted loop. The current `ToolDecision` has only `kind`, `name` and `arguments`. The loop must select a ready step, include its instruction in the **counted** request, and retain its identity across dispatch. `ShortTermMemory.record_tool` already requires a ready step ID, the actual outcome and a caller-supplied completion flag. For this demonstration, the trusted caller checks that the expected task was written for that step before supplying `completed=True`. A public `{"ok":true}` alone cannot unlock a dependent step. [Decision schema](/home/danish/projects/Multi-Agent-System/moonlight/src/moonlight/protocol/agent_decision.py) · [Memory and progress updates](/home/danish/projects/Multi-Agent-System/moonlight/src/moonlight/runtime/short_term_memory.py)

## Runnable checkpoint after Task 10

**Proposed command**, from the repository root in the synced project environment:

```bash
uv run --no-sync python examples/module_02_agent.py checkpoint
```

**Input** is a fixed two-step authentication planning assignment. Create the requirements task first, then create the dependent verification-planning task. The responder supplies a plan, two tool decisions and a final proposal. The second action request must contain the first action’s public observation and verified progress.

**Expected output** is exit `0`, the two completed step IDs in prerequisite order, two matching in-memory task records, four model calls and two handler calls. The run must account for all six admissions, including the planning call. Dan can detect an uncharged planning call, an extra responder invocation, or progress advanced from a scripted answer alone. The companion integration test exercises the same entry point. Task 11’s full terminal classification is deferred to Task 11.

**Gate:** Dan runs the checkpoint and reports the expected result before the planner issues Task 11. A mismatch goes to Dan for a proposed correction.

## Final demonstration after Task 12

**Proposed command**, from the same directory:

```bash
uv run --no-sync python examples/module_02_agent.py demonstrate
```

**Input** is the authentication assignment, a scoped `tasks:create` grant, an approved project fact, explicit run limits and a deterministic responder. The proposed plan has four planning tasks. `design` comes first, `api` and `ui` each depend on `design`, and `review` depends on both. These are tasks to be created for future engineering work.

**Expected output** is a short report with one row per scenario. The successful row shows `completed`, four verified task records in the selected order `design, api, ui, review`, six model calls and four handler calls. The same-scope approved fact reaches the counted request. A separate run for another project cannot recall it. The command exits `0` only when the observed calls, effects, progress and terminal outcomes agree for every scenario.

| Scenario | Observable acceptance condition |
|---|---|
| Invalid plan or unmet dependency | An unknown prerequisite or cycle rejects the plan before dispatch. In a valid plan, `review` stays ineligible until both branches have verified effects. An early final proposal cannot produce `completed`. |
| Hidden tool, revoked grant or invalid arguments | The original offer, fresh authorization and strict argument validation each hold at their respective boundaries. The rejected action produces zero handler entries and zero completed steps for that action. |
| Malformed decision or explicit blockage | A malformed tagged response stops with a safe failure. A valid blocked proposal produces `blocked`. Neither triggers another call. |
| Tool failure or missing effect | A handler failure cannot advance progress or trigger automatic replay. A handler acknowledgment without the expected write leaves the step incomplete. Private return data stays out of model observations. |
| Request or cumulative budget exceeded | An oversized request stops before model entry. For step, token, estimated cost, elapsed-duration or repetition denial, the denied call never starts and the first budget reason remains visible. Duration is checked at admission. |
| Cancellation | The run exposes cancellation, makes no further model or handler call, and retains charges for any call already admitted. A side effect that occurred before cancellation is never replayed automatically. |

The integration test under `tests/integration/` must invoke the demonstration and compare the outcomes with observed effects. The existing test runner discovers that directory. At closeout Dan runs the final command, reruns the checkpoint, and reports the full `scripts/check.sh` result, including Module 01’s single-turn integration cases. The planner compares the implemented flow with the approved diagram before Dan decides on Module 03. [Test discovery](/home/danish/projects/Multi-Agent-System/moonlight/scripts/run_tests.py) · [Module 01 integration tests](/home/danish/projects/Multi-Agent-System/moonlight/tests/integration/test_tool_turn.py)

## Ownership and gaps

| Remaining task | Connection covered by the locked checklist | Detail proposed for approval |
|---|---|---|
| **10 · Agent Loop and ReAct Execution** | Connects decisions, ready steps, memory, admission and authorized dispatch into a deterministic multi-turn assignment. | Own the initial budgeted plan request, selected-step binding, effect-check handoff, and the runnable checkpoint script and integration test. The checklist names the loop, but assigns no task explicitly to deliver the Section 4A checkpoint artifacts. |
| **11 · Agent Termination and Failure Handling** | Connects completion, cancellation, blockage, failure and budget exhaustion to an actual stop with no unsafe replay. | Own the mapping from observed runtime events to terminal outcomes, including early final proposals and failed effect checks. Use Task 10’s call and progress evidence. |
| **12 · End-to-End Agent Integration** | Owns the full authentication-planning demonstration and regression coverage. | Extend the checkpoint example and test with the four-step run and failure scenarios. Consume the production loop and terminal outcomes. |

**Two connections have no explicit implementation owner in the locked list:** obtaining the initial plan through a counted, budgeted model request, and supplying concrete evidence that an admitted `create_task` call satisfied the selected step. Task 05 validates a plan supplied by a caller. Task 07 explicitly places completion verification with the future loop. Task 09 supplies admission and accounting. None supplies the code that joins those boundaries. I propose **Task 10** own both connections, with **Task 12** demonstrating them end to end. Otherwise a preloaded plan and a hard-coded completion flag could give Dan a passing demonstration without proving either behavior. [Plan parser](/home/danish/projects/Multi-Agent-System/moonlight/src/moonlight/protocol/execution_plan.py) · [Task 07 caller responsibility](/home/danish/projects/Multi-Agent-System/moonlight/docs/implementation/module-02/task-07/task.md:76) · [Budget admission](/home/danish/projects/Multi-Agent-System/moonlight/src/moonlight/runtime/execution_budget.py)

**Outside all 12 tasks:** implementing the authentication feature in an isolated workspace, running its software tests, obtaining independent review of the code, and delivering a diff for Dan to accept. The in-memory task records prove planning effects only. Durable recovery, live-provider behavior and production cost measurement also remain outside Module 02. The contribution to the first working version is a bounded worker that later engineering and verification workflows can call.

**Pending decision.** Approve or revise this target, including Task 10 ownership of the two connections and checkpoint artifacts. The proposal retains the 12 task IDs and their order. No files were edited, no tests were run, and the locked checklist is unchanged.