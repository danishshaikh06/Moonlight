# Moonlight · Module 03 · Capability Target

**APPROVED · Revision 2 · 1 January 2027**

[Locked Module 03 checklist](checklist.md)

Planning baseline — `main` at
`4bbd14306b05a00ffd25f462c97cc2248f2e3a7f`.

This document defines the approved working result. Components marked
PLANNED remain to be implemented through the eight individually
authorized tasks.

## 1. Working result

Dan can submit a structured feature-planning brief.

> Plan a password-reset feature covering the API and user interface.
> Include the design decisions, implementation planning tasks and
> acceptance requirements.

Moonlight will:

1. Validate the brief and determine the required assignments.
2. Create a verified design planning record.
3. Pass approved design information to dependent assignments.
4. Execute independent API and UI planning concurrently.
5. Collect verified planning records and declared criterion references.
6. Evaluate the assembled package against the original requirements.
7. Correct one deliberately introduced planning deficiency.
8. Independently re-evaluate the revised package.
9. Return the consolidated plan and execution evidence.

Dan can inspect the actual planning records, dependencies, findings,
revision history, resource consumption and terminal outcome.

The delivered capability is an offline, bounded feature-planning
workflow. Implementation of the proposed software remains future work.

## 2. Reuse of previous modules

### Module 01 · LLM basics

[Module 01 completion summary](../module-01/checklist_completion_summary.md)

Reuse:

- `protocol/model_request.py`
- `tools/tool_registry.py`
- `tools/schemas.py`
- `tools/tool_dispatcher.py`

The worker constructs counted requests through `build_model_request`.
Tool proposals retain the original visibility check, fresh authorization,
strict argument validation and trusted handler dispatch.

Every planning write uses the existing `CreateTaskArgs` schema.
Handler-private data remains internal. Public observations retain
the existing serialization boundary.

The original `runtime/tool_turn.py` integration behavior remains
covered by regression tests.

### Module 02 · Agent fundamentals

[Module 02 capability target](../module-02/capability_target.md)

[Module 02 completion summary](../module-02/checklist_completion_summary.md)

Reuse:

- `agents/agent_registry.py`
- `agents/agent_permissions.py`
- `runtime/execution_context.py`
- `protocol/execution_plan.py`
- `protocol/agent_decision.py`
- `protocol/decision_json.py`
- `runtime/dependency_evaluation.py`
- `runtime/short_term_memory.py`
- `runtime/long_term_memory.py` where scoped knowledge is required
- `runtime/execution_budget.py`
- `runtime/agent_loop.py`

Each assignment calls `run_agent_loop` under a unique execution
context, with isolated memory, budget, scoped grants and a trusted
effect verifier.

The outer workflow reuses `ExecutionPlan` and `evaluate_dependencies`
for assignment readiness. Workers retain their own internal plans.

The coordinator owns the outer graph. Worker proposals cannot change
assignment dependencies or execution authority.

Existing run-local memory and execution budgets retain their
single-writer assumptions.

### Module 02 follow-up protections

[M02-FIX-01 completion](../standalone/m02-fix-01/checklist_completion_summary.md)

Preserve independent dependency assertions, reconciliation of
reservation evidence and enforcement of offline responder output
allowances throughout the new workflow.

## 3. Architecture and flow

Paths are relative to `src/moonlight/` unless they begin with
`examples/` or `tests/`.

PLANNED identifies components and connections introduced by Module 03.

```mermaid
flowchart TD
    E["M03 PLANNED · Runnable workflow<br/>examples/module_03_workflow.py"]
    IT["M03 PLANNED · Integration verification<br/>tests/integration/test_module_03_workflow.py"]

    R["M03 T01 PLANNED · Brief, criteria and routing<br/>protocol/workflow_request.py"]
    O["M03 T04–05 PLANNED · Workflow coordinator<br/>runtime/planning_workflow.py"]
    P["M02 · Validated assignment graph<br/>protocol/execution_plan.py"]
    D["M02 · Assignment readiness<br/>runtime/dependency_evaluation.py"]
    B["M03 T03 PLANNED · Workflow resource limits<br/>runtime/workflow_budget.py"]

    W["M03 T02 PLANNED · Scoped planning worker<br/>runtime/planning_worker.py"]
    C["M02 · Identity and scope<br/>agents/agent_registry.py<br/>agents/agent_permissions.py<br/>runtime/execution_context.py"]
    L["M02 · Sequential agent loop<br/>runtime/agent_loop.py"]
    M["M02 · Run memory<br/>runtime/short_term_memory.py<br/>runtime/long_term_memory.py"]
    Q["M01 · Counted model request<br/>protocol/model_request.py"]
    U["M02 · Worker admissions<br/>runtime/execution_budget.py"]
    F["M03 PLANNED · Deterministic responder<br/>examples/module_03_workflow.py"]
    A["M02 · Plan and decision parsing<br/>protocol/execution_plan.py<br/>protocol/agent_decision.py<br/>protocol/decision_json.py"]
    T["M01 · Authorized tools<br/>tools/tool_registry.py<br/>tools/schemas.py<br/>tools/tool_dispatcher.py"]
    H["M03 T02 PLANNED · In-memory writes and effect checks<br/>runtime/planning_worker.py"]
    K["M03 T02 PLANNED · Verified record and criterion references<br/>protocol/workflow_result.py"]

    J["M03 T04–05 PLANNED · Handoffs and collection<br/>runtime/planning_workflow.py"]
    V["M03 T06 PLANNED · Requirement evaluation<br/>runtime/plan_evaluation.py"]
    X["M03 T07 PLANNED · Targeted revision<br/>runtime/planning_workflow.py"]
    Z["M03 T08 PLANNED · Consolidated package<br/>protocol/workflow_result.py"]
    S["M03 PLANNED · Stop and cleanup<br/>runtime/planning_workflow.py<br/>protocol/workflow_result.py"]

    IT -->|"Invoke command and inspect evidence"| E
    E -->|"Feature brief and trusted bindings"| R
    R -->|"Validated assignments"| P
    R -->|"Authoritative acceptance requirements"| V
    R -->|"Invalid or unsupported request"| S
    P -->|"Validated graph"| D
    P -->|"Invalid graph"| S
    D -->|"Ready assignments"| O
    D -->|"Inconsistent progress or no eligible work"| S
    O -->|"Reserve worker capacity"| B
    B -->|"Capacity denied"| S
    B -->|"Admitted scoped assignment"| W

    W -->|"Unique execution and assigned criteria"| C
    C -->|"Trusted bindings"| L
    C -->|"Invalid scope"| S
    L -->|"Run-local observations and progress"| M
    M -->|"Scoped facts and history"| Q
    L -->|"Initial planning request"| Q
    Q -->|"Counted request"| U
    Q -->|"Overflow or request failure"| S
    U -->|"Admitted model request"| F
    U -->|"Worker budget exhausted"| S
    F -->|"Bounded response"| A
    F -->|"Responder failure or oversized reply"| S
    A -->|"Valid plan or decision"| L
    A -->|"Invalid or premature response"| S

    L -->|"Proposed tool action"| U
    U -->|"Admitted tool proposal"| T
    T -->|"Authorized validated arguments"| H
    T -->|"Unavailable, invalid or failed tool"| S
    H -->|"Verified effect and safe observation"| L
    H -->|"Missing or incorrect effect"| S

    L -->|"Blocked, failed or cancelled"| S
    L -->|"Completed run and final reference document"| K
    H -->|"Actual verified planning write"| K
    K -->|"Malformed references or missing evidence"| S
    K -->|"Bound planning record and usage"| J
    J -->|"Verified progress and design handoff"| D
    J -->|"Complete assignment set"| V
    J -->|"Missing, duplicate or foreign evidence"| S
    J -->|"Reconcile retained worker usage"| B

    V -->|"All criteria satisfied"| Z
    V -->|"Correctable findings"| X
    V -->|"Invalid evidence or evaluator failure"| S
    X -->|"One permitted revised assignment"| B
    X -->|"Revision limit exhausted"| S
    O -->|"Cancellation or coordination failure"| S

    Z -->|"Consolidated package and evidence"| E
    S -->|"Reason, retained effects and usage"| E
```

Repeated worker executions share the same architectural path.

Task 05 permits up to two independent workers to occupy that path
concurrently.

The coordinator collects terminal evidence and performs cleanup
before returning a workflow outcome. Cancellation continues to
propagate after evidence capture.

## 4. Feature request routing

Task 01 owns deterministic routing from a validated structured brief.

| Requested scope | Required graph |
|---|---|
| API only | `design → api` |
| UI only | `design → ui` |
| API and UI | `design → [api, ui]` |

Both API and UI require verified design completion. Neither branch
depends on the other.

Empty, contradictory and unsupported scopes stop before worker
admission or model entry.

The application retains ownership of routing and assignment creation.

## 5. Acceptance criteria and planning records

### Authoritative requirements

Task 01 introduces the workflow request schema in
`protocol/workflow_request.py`.

Each acceptance criterion contains:

| Field | Responsibility |
|---|---|
| `criterion_id` | Unique, stable identifier within the feature brief |
| `description` | Observable acceptance requirement |
| `assignment_id` | Assignment responsible for addressing it |

Example input fragment:

```json
{
  "acceptance_criteria": [
    {
      "criterion_id": "AC01",
      "description": "Define the password-reset interface.",
      "assignment_id": "design"
    },
    {
      "criterion_id": "AC02",
      "description": "Plan the password-reset API.",
      "assignment_id": "api"
    },
    {
      "criterion_id": "AC03",
      "description": "Plan the password-reset form.",
      "assignment_id": "ui"
    }
  ]
}
```

Reject duplicate criterion IDs, invalid identifiers, empty requirements
and assignments outside the selected workflow.

The original validated brief remains the authoritative source of
expected coverage.

### Worker criterion references

Task 02 introduces workflow-specific result validation in
`protocol/workflow_result.py`.

Preserve the existing `CreateTaskArgs` fields:

- `title`
- `description`
- `department`
- `priority`

No change is approved to the existing tool schema, registry,
`AgentDecision` or `AgentLoopResult`.

Place the assigned requirements in the worker's counted context.

The existing final answer carries a bounded JSON reference document.

```json
{
  "kind": "final",
  "answer": "{\"criterion_refs\":[\"AC02\"]}"
}
```

Treat the answer as untrusted data. Decode it through the existing
bounded JSON decoder and strictly validate the workflow-specific
reference structure.

Duplicate references and malformed documents fail at the worker
boundary.

The trusted application binds the references to execution identity,
the attempt and the actual verified task write.

Example assembled record:

```json
{
  "assignment_id": "api",
  "run_id": "password-reset-api-01",
  "attempt": 1,
  "criterion_refs": ["AC02"],
  "task": {
    "title": "Plan password-reset API",
    "description": "Define the password-reset API request and response.",
    "department": "engineering",
    "priority": "high"
  }
}
```

The worker supplies proposed criterion references. The application
supplies trusted identity, attempt information and the independently
verified planning record.

A valid reference document cannot establish that a task was written.

### Evaluation rules

Task 06 compares observed coverage against the original feature brief
in `runtime/plan_evaluation.py`.

| Condition | Required outcome |
|---|---|
| All required references present exactly once for their assigned record | Pass the reference check |
| Required reference missing | Return an actionable finding |
| Unknown criterion ID | Reject invalid evidence |
| Criterion assigned to another worker | Reject inconsistent evidence |
| Duplicate reference within a worker response | Reject malformed output at the worker boundary |
| References without a verified write | Reject completion |
| Required reference still missing after revision | Stop at the revision limit |

Expected coverage must never be copied into observed worker output.

Criterion references establish declared structural coverage.
Semantic satisfaction of arbitrary requirements remains unverified.

## 6. Worker authority and handoffs

Task 02 executes each assignment using a unique run ID, trusted project
and task scope, the existing `planning.planner` role and the minimum
permitted grants.

Each successful demonstration worker obtains a one-step internal plan,
makes one authorized `create_task` call, verifies its actual effect and
returns its final criterion references.

Task 04 passes bounded, explicitly selected design information into the
dependent worker's counted request.

The design assignment must complete successfully before any dependent
assignment becomes eligible.

Handoffs cannot:

- Grant permissions.
- Change registered agent identity.
- Expand assignment scope.
- Rewrite the dependency graph.
- Introduce unrelated project data.
- Disclose private handler receipts or raw failure details.

The integration test must confirm that the information passed into
the dependent request originated from the actual verified design
record.

## 7. Workflow resource limits

Task 03 owns workflow-wide resource accounting in
`runtime/workflow_budget.py`.

The existing `ExecutionBudget` remains local to every worker.

Before launching work, the coordinator conservatively allocates
capacity within the overall workflow limits.

| Resource | Maximum |
|---|---:|
| Concurrent workers | 2 |
| Initial worker executions | 3 |
| Additional revision executions | 1 |
| Total worker executions | 4 |
| Admissions per worker | 4 |
| Total workflow admissions | 16 |

Apply cumulative token and estimated-cost bounds through conservative
worker allocations.

Individual model and tool admissions retain the existing runtime's
accounting rules.

Verify:

- Exact capacity fits.
- Excess capacity prevents worker entry.
- Concurrent allocations cannot exceed the overall allowance.
- Failed and cancelled calls retain admitted charges.
- Counted but denied requests are excluded from admitted usage.
- Workflow totals reconcile with worker snapshots and independently
  retained model and tool admission evidence.
- Corrupting related totals together cannot bypass validation.

The offline demonstration uses the existing character-count proxy
and enforces the configured output allowance on every responder.

The resulting accounting represents reservations and estimated
fixture costs. Live-provider billing remains outside scope.

## 8. Mid-module checkpoint

**Owner — Task 04**

Runnable script:

`examples/module_03_workflow.py`

Integration test:

`tests/integration/test_module_03_workflow.py`

### Command

Run from the repository root with the locked project environment
prepared.

```bash
uv run --no-sync python examples/module_03_workflow.py checkpoint
```

### Input

A deterministic password-reset feature brief requiring design and
API planning only.

The design record establishes a synthetic password-reset interface
requirement. The API worker must receive that verified requirement
through its counted request.

### Expected output

| Measurement | Expected result |
|---|---|
| Workflow status | `completed` |
| Route | API only |
| Assignment order | `design`, `api` |
| Worker executions | 2 |
| Verified planning records | 2 |
| Model calls | 6 |
| Handler calls | 2 |
| Total admissions | 8 |
| Design handoff observed | `true` |
| Exit status | `0` |

The checkpoint must exercise real Task 03 resource controls and the
Task 04 sequential coordinator.

Its integration test must also establish that a failed design
assignment or denied capacity prevents dependent execution.

**Approval gate.** The planner cannot issue Task 05 until Dan reports
the expected checkpoint result.

## 9. Parallel execution and collection

Task 05 owns bounded concurrent execution and deterministic collection.

After design planning succeeds, the coordinator launches the independent
API and UI assignments when their resource allocations fit.

Use Python standard-library asynchronous concurrency.

Prove overlap with observable synchronization events. Timing alone
cannot establish concurrency.

The integration tests must exercise API-first and UI-first completion.

Collect successful records in declared assignment order regardless
of the order in which workers finish.

A failed or blocked child prevents successful aggregation. Cancel and
await outstanding siblings under the approved fail-fast policy.

Capture cancellation evidence at the immediate agent-loop boundary
and preserve observed writes and charges.

Unsuccessful returned agent results require explicit handling by the
coordinator.

## 10. Evaluation and bounded correction

Task 06 evaluates the assembled planning records against the original
feature brief.

Check:

- Required assignments and exact assignment coverage.
- Trusted project, execution and assignment identity.
- Actual verified planning effects.
- Required department and priority.
- Explicit acceptance-criterion references.
- Missing, duplicate, unexpected or inconsistent evidence.

Return structured findings identifying the affected assignment and
unmet requirement.

Task 07 owns one permitted targeted revision and re-evaluation.

For the primary demonstration, the initial UI planning record contains
an incorrect priority.

The evaluator identifies the discrepancy. The coordinator supplies
the affected worker with the original scoped assignment, retained
design information and specific finding.

The revised execution must respect the remaining workflow capacity.

Retain the successful design and API records unchanged. Preserve both
UI attempts as execution evidence.

Select the corrected UI record only after re-evaluation succeeds.

A persistent deficiency stops at the revision limit with unresolved
findings visible.

This correction applies to in-memory planning drafts. Automatic replay
of failed external operations remains prohibited.

## 11. Final demonstration

**Owner — Task 08**

### Command

```bash
uv run --no-sync python examples/module_03_workflow.py demonstrate
```

### Input

A deterministic password-reset feature-planning brief containing:

- Synthetic project and request identity.
- API and UI planning requirements.
- Explicit acceptance criteria and assignment mappings.
- Required departments and priorities.
- Scoped planning permissions.
- Bounded worker and workflow resource limits.
- One deliberately deficient initial UI planning record.

### Expected successful outcome

The primary corrected scenario must report the following values.

```json
{
  "scenario": "targeted_revision",
  "status": "completed",
  "route": "api_and_ui",
  "assignments": ["design", "api", "ui"],
  "worker_executions": 4,
  "max_concurrent_workers": 2,
  "verified_writes": 4,
  "selected_records": 3,
  "evaluation_rounds": 2,
  "revision_count": 1,
  "revised_assignments": ["ui"],
  "model_calls": 12,
  "handler_calls": 4,
  "admitted_steps": 16,
  "remaining_findings": []
}
```

The complete report additionally includes the selected planning
records, criterion references, assignment dependencies, initial
findings, retained attempt evidence, reservation totals and terminal
reasons.

Four verified writes produce three selected records because the
initial UI draft is superseded.

### Required demonstration scenarios

| ID | Scenario | Observable acceptance condition |
|---|---|---|
| W01 | API-only request | Design and API execute. UI never starts. |
| W02 | UI-only request | Design and UI execute. API never starts. |
| W03 | Combined request | Both dependent workers overlap and produce one complete package without revision. |
| W04 | Targeted revision | Only the deficient UI assignment executes again. Re-evaluation succeeds. |
| W05 | Invalid request | Reject before worker admission or model entry. |
| W06 | Failed design | Neither dependent worker starts. |
| W07 | Invalid or foreign handoff | Reject without disclosing information or starting dependent work. |
| W08 | Worker permission denial | The unauthorized handler is never entered. No successful package is returned. |
| W09 | Incorrect or missing effect | An acknowledgment cannot establish successful completion. |
| W10 | Parallel worker failure | Outstanding work is stopped and collected. Retained effects remain inspectable. |
| W11 | Missing or duplicate result | Aggregation rejects incomplete or inconsistent evidence. |
| W12 | Persistent evaluation failure | One revision is attempted. Another revision is denied and unresolved findings remain visible. |
| W13 | Workflow resource exhaustion | An unaffordable assignment never starts. Previous reservations remain recorded. |
| W14 | Workflow cancellation | Active workers are cancelled and awaited. No further work starts or replays. |
| W15 | Oversized model reply | The affected worker stops before consuming the excessive reply and retains its admission charge. |

The command exits zero only when all fifteen scenarios match their
expected outcomes, including the deliberate failure cases.

## 12. Independent verification

The integration tests must:

- Invoke the real runnable example.
- Exercise the production coordinator, worker runtime, dispatcher,
  effect verification, evaluator and revision logic.
- Compare assignment graphs against independently defined expectations.
- Confirm verified design information reaches counted and delivered
  dependent requests.
- Verify worker-supplied criterion references independently against
  the authoritative feature brief.
- Prove concurrent execution using synchronization events.
- Exercise both worker completion orders.
- Verify which assignments were revised.
- Reconcile selected records with actual writes and retained attempts.
- Independently calculate reservation totals from admitted request
  evidence.
- Reject deliberately corrupted report data.
- Confirm private information remains outside public output.
- Preserve all 306 baseline regression tests and previous capabilities.

Only models and external services may be simulated.

### Final verification commands for Dan

```bash
./scripts/check.sh
uv run --no-sync python examples/module_02_agent.py checkpoint
uv run --no-sync python examples/module_02_agent.py demonstrate
uv run --no-sync python examples/module_03_workflow.py checkpoint
uv run --no-sync python examples/module_03_workflow.py demonstrate
```

All commands must exit successfully.

The Module 01 single-turn integration cases remain part of the full
regression suite.

Dan supplies the execution evidence against the reviewed revision.

## 13. Connection ownership

| Connection | Owner |
|---|---|
| Feature brief → validated requirements and assignment graph | Task 01 |
| Assignment → scoped agent execution | Task 02 |
| Worker final answer → validated criterion references | Task 02 |
| Verified write → bound planning record | Task 02 |
| Worker capacity → workflow accounting | Task 03 |
| Design record → dependent counted request | Task 04 |
| Sequential coordinator → runnable checkpoint and integration test | Task 04 |
| Ready assignments → concurrent execution | Task 05 |
| Worker outcomes → deterministic collection | Task 05 |
| Collected records and authoritative criteria → findings | Task 06 |
| Findings → targeted revision → re-evaluation | Task 07 |
| Selected records → consolidated planning package | Task 08 |
| Complete demonstration and regression evidence | Task 08 |

Every approved connection has an implementation owner within
the locked eight-task sequence.

## 14. Known gaps after Module 03

| Capability | Remaining gap |
|---|---|
| Model-driven routing | Interpret unrestricted natural-language requests and independently select a workflow. |
| Dynamic decomposition | Generate the outer assignment graph, dependencies, worker count and responsibilities dynamically. Existing worker-internal plans remain available. |
| Model-based evaluation | Assess semantic correctness, completeness, engineering quality and suitability through a model-based evaluator. |
| Semantic acceptance verification | Establish that planning content genuinely satisfies each referenced criterion. |
| Durable workflow recovery | Persist state and resume interrupted work without duplicate execution. |
| Human approval transitions | Enforce approval decisions inside a running Moonlight workflow. |
| Autonomous department coordination | Introduce managers, supervisors, delegation and structured inter-agent communication. |
| Feature implementation | Generate and modify code within an isolated workspace. |
| Software verification | Execute generated software tests and independently review the implementation. |
| Delivery | Produce the implementation diff and supporting evidence for Dan's acceptance. |
| Live providers | Establish provider-specific generation limits, reliability, actual usage and billing. |

The module demonstrates deterministic routing, application-owned
coordination, concurrent execution, structural evaluation and
bounded model-driven revision.

## 15. Contribution toward the first working version

Module 01 established authorized tool execution.

Module 02 established bounded individual agent execution.

Module 03 coordinates multiple bounded executions to transform a
supported feature brief into a consolidated planning package with
inspectable evidence and targeted correction.

The remaining product workflow requires isolated implementation,
software testing, independent verification and delivery of a diff
for Dan's acceptance.

## 16. Closeout gate

At closeout, compare the implemented workflow with this approved
architecture diagram and report any differences.

Changes to the target require Dan's approval.

Record the demonstration evidence and Dan's decision in the module
checklist.

Module 04 cannot be previewed or started until Dan has reported
the expected final demonstration, confirmed earlier demonstrations
still pass, accepted Module 03 and authorized progression.