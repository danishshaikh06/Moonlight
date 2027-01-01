# Moonlight · Module 03 · Workflow Patterns

**LOCKED · Revision 2 · 8 tasks**

Dan approved the complete Revision 2 sequence and accompanying
capability target on 1 January 2027.

**Current status.** 0 of 8 tasks accepted. No individual task has
been requested or authorized for implementation.

[Approved capability target](capability_target.md)

## Objective

Extend Moonlight's bounded single-agent runtime into an application-owned
workflow that coordinates multiple scoped executions toward one
feature-planning objective.

Moonlight must validate a structured feature brief, route assignments,
chain dependent work, execute independent assignments concurrently,
evaluate the assembled planning package, perform a bounded targeted
revision and return inspectable execution evidence.

## Approved baseline

Planning revision — `4bbd14306b05a00ffd25f462c97cc2248f2e3a7f`.

- Module 01 completed with nine accepted tasks.
- Module 02 completed with twelve accepted tasks and Dan's module
  approval.
- Standalone M02-FIX-01 completed and accepted.
- Latest recorded regression baseline includes 306 passing tests.
- All three Module 02 offline findings were closed through PR #14.
- No open known issue was due before Module 03 at approval.

References:

- [Module 01 completion](../module-01/checklist_completion_summary.md)
- [Module 02 checklist](../module-02/checklist.md)
- [Module 02 completion](../module-02/checklist_completion_summary.md)
- [Module 02 capability target](../module-02/capability_target.md)
- [Module 02 independent review](../module-02/verification_report.md)
- [M02-FIX-01 completion](../standalone/m02-fix-01/checklist_completion_summary.md)
- [Known issues](../../known-issues.md)

## Approved dependencies

Reuse the existing Python 3.11 runtime, Pydantic validation conventions,
unittest infrastructure and uv-managed environment.

The planning baseline uses Python 3.11.18, uv 0.14.0 and locked
Pydantic 2.14.4.

Reuse Module 01 request construction, tool schemas, registry,
authorization, dispatch and safe result serialization.

Reuse Module 02 agent definitions, permission policies, execution
contexts, execution plans, dependency evaluation, run-local memory,
execution budgets, verified tool effects and structured termination.

Preserve the sequential, single-writer assumptions of each existing
agent execution. Coordinate independent executions above that boundary.

Use Python standard-library asynchronous concurrency. No new dependency
is approved for this module.

## Approved sequence

Dependencies refer to Module 03 tasks unless marked M01 or M02.

| ID | Assignment | What it delivers | Builds on | Verification |
|---|---|---|---|---|
| 01 | Feature Request Routing and Workflow Planning | Validate the feature brief, acceptance requirements and assignment mappings. Derive the required workflow graph deterministically. | M02 planning and dependency evaluation | API-only, UI-only and combined requests produce the expected graphs. Invalid requests start no work. |
| 02 | Scoped Planning Worker Execution | Run one isolated planning assignment through the existing agent loop. Bind structured criterion references to its verified planning write and trusted execution identity. | 01, M01 dispatch, M02 runtime | Verify actual effects and references belong to the correct execution. Reject unauthorized, malformed and unverified results. |
| 03 | Workflow Resource Limits and Accounting | Establish workflow-wide worker capacity, conservative allocations, cumulative limits and independently reconcilable execution evidence. | 01–02, M02 execution budgets | Verify exact-fit and excess-capacity boundaries, retained charges after failures and cancellation, and cumulative usage. |
| 04 | Sequential Workflow Chaining and Checkpoint | Connect design planning to a dependent assignment through a validated handoff and real workflow resource controls. Deliver the runnable checkpoint and integration test. | 01–03 | Two connected worker executions produce the expected records, counted handoff and accounting. Failed design prevents dependent execution. |
| 05 | Parallel Execution and Result Collection | Execute independent assignments concurrently with isolated state, bounded concurrency, sibling cleanup and deterministic aggregation. | 01–04 | Prove actual overlap, both completion orders, stable collection and safe failure handling. |
| 06 | Workflow Evaluation and Actionable Findings | Independently evaluate verified planning records against authoritative requirements, expected metadata and observed criterion references. | 01, 02, 05 | Detect incorrect coverage, missing or duplicate records, incorrect metadata and inconsistent evidence. |
| 07 | Bounded Evaluator–Optimizer Loop | Send actionable findings to the affected assignment, retain unaffected results and re-evaluate one permitted revised draft. | 02–06 | Only the deficient assignment executes again. Persistent findings stop at the revision limit. |
| 08 | End-to-End Feature Planning Workflow | Deliver the consolidated planning package, complete demonstration, failure scenarios and regression coverage. | 01–07 | All 15 required scenarios and previous demonstrations produce the approved outcomes. |

## Workflow pattern coverage

| Pattern | Tasks |
|---|---|
| Chaining | 04 |
| Routing | 01 |
| Parallelization | 05 |
| Orchestrator–workers | 01–05 |
| Evaluator–optimizer | 06–07 |
| Integrated demonstration | 08 |

## Architecture decisions

- The application owns workflow routing, assignment identity,
  dependencies, scheduling and resource allocation.
- Each planning worker uses the existing `planning.planner` identity
  and a unique execution context.
- Workers cannot expand authority, create workflow assignments or
  alter the outer dependency graph.
- Existing single-agent execution remains sequential.
- Independent workers receive separate memory, execution budgets
  and scoped handler bindings.
- A trusted in-memory handler records actual validated task writes.
- Preserve `CreateTaskArgs`, its exported schema, `AgentDecision`
  and `AgentLoopResult`.
- Module 03 introduces workflow-specific request and result schemas.
- The structured feature brief owns authoritative acceptance criteria.
- Workers return proposed criterion references through their existing
  final-answer boundary.
- Trusted application code associates validated references with
  verified planning writes and execution identity.
- Evaluation compares observed references against independently
  retained requirements.
- The evaluator checks measurable structural requirements.
- Failures and cancellation preserve observed writes and admitted
  usage. Automatic replay is prohibited.

## Approved execution limits

| Resource | Limit |
|---|---:|
| Concurrent workers | 2 |
| Initial worker executions | 3 |
| Additional targeted revision executions | 1 |
| Total worker executions | 4 |
| Maximum admissions per worker | 4 |
| Maximum workflow admissions | 16 |

Token and estimated-cost limits also apply across the workflow through
conservative worker allocations.

Offline responders must enforce their configured output allowance.

## Mid-module checkpoint

Task 04 owns the checkpoint script and its integration test.

Run from the repository root in the synchronized project environment.

```bash
uv run --no-sync python examples/module_03_workflow.py checkpoint
```

The API-only password-reset planning request must produce two verified
records in the order `design`, `api`, with two worker executions,
six model calls, two handler calls, eight admissions and a verified
design handoff. Exit status must be zero.

A failed design assignment must prevent the dependent API execution.

**Checkpoint gate.** The planner must not issue Task 05 until Dan
reports the expected checkpoint result.

## Module completion demonstration

Task 08 owns the final demonstration.

```bash
uv run --no-sync python examples/module_03_workflow.py demonstrate
```

The demonstration must exercise the real workflow coordinator,
worker runtime, dispatch, effect verification, evaluation, revision
control and evidence collection.

The primary corrected scenario must return three selected planning
records from four verified writes, with the UI assignment revised
once. It must report four worker executions, two evaluation rounds,
twelve model calls, four handler calls and sixteen admissions.

All fifteen scenarios defined in the approved capability target must
match their expected outcomes.

Dan also verifies the Module 03 checkpoint, both Module 02 commands,
the Module 01 integration behavior and the complete regression suite.

## Scope exclusions

- Model-driven routing of unrestricted requests.
- Dynamic generation of the outer assignment graph.
- Model-based evaluation and semantic acceptance verification.
- Durable state machines, persisted workflow checkpoints, restart
  recovery and general retry policies.
- Autonomous supervisors, department hierarchies, dynamic delegation
  and cross-agent messaging.
- Live model providers, production billing and model-routing frameworks.
- Production databases, distributed workers and queues.
- Source-code generation, workspace modification and execution of
  generated software.
- Independent software verification, production evaluation systems,
  deployment, dashboards and production observability.

These exclusions remain future roadmap considerations.

## Completion and approval gates

Follow `AGENTS.md` and the applicable planner instructions.

Each task requires an individual request, contract approval,
understanding report, separate implementation approval, verification
evidence, independent review and Dan's acceptance.

After the completion report, the coding agent stops. Module records
may be updated only after Dan's separate documentation authorization.

After all eight tasks are accepted, the coding agent prepares the
final checklist completion documentation under the applicable
authorization. The planner independently reviews the integrated
result against the approved capability target.

A successful test suite alone cannot establish module completion.

Dan must accept the demonstrated capability and separately authorize
progression before Module 04 is previewed or started.

## Revision and approval history

### Revision 1 · Proposed

The original proposal contained seven tasks, with workflow resource
accounting, sequential chaining and the runnable checkpoint combined
in Task 03.

Dan requested clarification of criterion-reference storage,
explicit documentation of model-driven capability gaps and an
assessment of the Task 03 scope before approval.

Revision 1 was never locked.

### Revision 2 · LOCKED · 1 January 2027

Dan approved the revised eight-task sequence and capability target.

The revision:

- Preserves the existing `CreateTaskArgs` schema.
- Introduces workflow-specific acceptance requirements and criterion
  references.
- Separates workflow resource accounting into Task 03.
- Assigns sequential chaining and the runnable checkpoint to Task 04.
- Moves parallel execution, evaluation, revision and final integration
  to Tasks 05–08 respectively.
- Explicitly records model-driven routing, dynamic outer decomposition,
  model-based evaluation and semantic acceptance verification as gaps.
- Preserves all fifteen final demonstration scenarios and the
  previously proposed execution limits.

The lock authorizes the sequence only.

No Module 03 task has been accepted at issue.