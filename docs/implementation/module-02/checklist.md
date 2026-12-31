# Moonlight · Module 02 · Agent Fundamentals

**LOCKED · Revision 1 · 12 tasks**  
Dan approved the complete sequence on 29 December 2026 after approving Module 01 closeout and progression. Dan subsequently requested Task 01 planning. No implementation is authorized by this lock.

## Objective and baseline

Turn the accepted single-turn workflow into a bounded single-agent runtime. A worker should plan an assignment, select a ready step, act within its authority, use observations and stop with an explicit outcome.

The [Module 01 record](../module-01/checklist_completion_summary.md) covers nine accepted tasks and 118 reported passing tests. Its pending progression note predates Dan’s approval in conversation. The reviewed [main revision b05afc4](https://github.com/danishshaikh06/Moonlight/tree/b05afc4145ead80d6d6c8838d004035671982718) provides AgentContext, build_model_request, ToolSpec, TOOL_REGISTRY, dispatch_tool_result, serialize_tool_result and run_tool_turn. Reuse these boundaries and preserve the single-turn behavior.

## Approved sequence

Dependencies below are within Module 02 unless marked M01. Every task requires its own instruction, contract, understanding review, implementation approval and acceptance.

| ID | Assignment | What it delivers | Builds on | Verification |
|---|---|---|---|---|
| 01 | Agent Definition and Registry | Reusable agent identities, responsibilities and trusted prompts | M01 context and registry conventions | Resolve known definitions and reject unknown IDs |
| 02 | Agent Permission Policies | Application-owned agent permission dictionary and effective grant function | 01, M01 permissions | Restrict and revoke grants without model control |
| 03 | Agent Execution Context | Run identity, execution limits and task-scoped authority around the existing context | 01–02, M01 AgentContext | Independent runs keep their identities and authority separate |
| 04 | Agent Decision Schema | Distinct tool, final-answer and blocked decisions | 03, M01 tool decision | Reject malformed or ambiguous variants |
| 05 | Planning and Task Decomposition | Structured steps and prerequisite relationships | 03–04 | Reject invalid references and cycles |
| 06 | Dependency Evaluation | Determine which steps are ready, blocked or completed | 05 | Unmet prerequisites prevent premature execution |
| 07 | Short-Term Memory | Bounded run history of actions, observations and progress | 03–06, M01 request limits | Keep runs isolated and respect context limits |
| 08 | Long-Term Memory Boundary | Scoped in-memory storage and retrieval of approved reusable knowledge | 03, 07 | Reuse approved knowledge across runs without project leakage |
| 09 | Execution Budgets and Stop Conditions | Step, token, cost, duration and repeated-action limits | 03, 07–08 | Prevent another action when a limit is reached |
| 10 | Agent Loop and ReAct Execution | Repeat bounded decisions, actions and observations through existing tool infrastructure | 04–09, M01 turn | Complete a deterministic multi-turn assignment |
| 11 | Agent Termination and Failure Handling | Distinguish completion, cancellation, blockage, failure and exhausted budgets | 09–10 | Each terminal outcome stops further execution without unsafe replay |
| 12 | End-to-End Agent Integration | Demonstrate the integrated single-agent runtime and regression coverage | 01–11 | Dan verifies the full demonstration below |

## Completion demonstration

Use a deterministic responder and in-memory handlers to plan a user authentication feature. Resolve the agent and effective grants, scope its assignment, decompose the work, select only ready steps, invoke authorized tools, record safe observations and continue to a structured outcome. Demonstrate permission denial, cancellation, malformed decisions, unmet dependencies and budget exhaustion. Show that the recorded outcome agrees with observed calls and that previous behavior remains covered.

The approved design uses agents on demand, an asynchronous Python loop, bounded run memory, scoped in-memory cross-run knowledge and conservative configurable usage accounting. Exclude live model reliability claims, production routing, multi-agent coordination, cross-agent communication, persistent orchestration, production databases, distributed execution and deployment. Durable storage is deferred. Do not install later-module frameworks for this checklist.

## Change and evidence history

- Revision 1, 29 December 2026. Dan approved all 12 tasks in the stated order. Task 01 requested for planning. No Module 02 task accepted at issue.
- Preserve this baseline. Present proposed changes, rationale and impact to Dan before revising the list. Keep task IDs and prior decisions intact.
- After each task completion report, the coding agent must stop.
Following independent planner review, Dan's acceptance and
Dan's separate documentation authorization, the coding agent
updates both module-level records.
- After all 12 tasks are accepted, the coding agent prepares
the final checklist completion documentation. The planner
independently reviews it. Dan approves module progression.
- Task 01 implementation is **Completed, Approved**. Dan approved implementation after reviewing the contract and understanding report. He ran 12 focused tests and 130 full-suite tests, both with exit `0` and zero failures, errors or skips. The coding agent reviewed the implementation against the contract and matched the file fingerprints to the test handoff. Dan separately approved recording the outcome after the report was written. [Task 01 verification report](task-01/task_completed_summary.md)
- Dan subsequently **accepted Task 01** after confirming the fix, as recorded in the [Task 02 contract](task-02/task.md) and the [Module 02 progress summary](checklist_completion_summary.md). The preceding entry records the status at the time of the Task 01 documentation update.
- Task 02 implementation is **Completed, Approved**. Dan approved implementation after reviewing the contract and understanding report, then separately approved recording the outcome after the completion report. Dan’s focused run passed all 14 tests and the full run passed all 144, including U17. Both exited `0` with zero failures, errors or skips. The coding agent reviewed the implementation against the contract and matched the file fingerprints to the test handoff. [Task 02 verification report](task-02/task_completed_summary.md)
- Task 01 history clarification. At `c896f48`, the checklist recorded completion with acceptance pending. Dan later accepted Task 01, and the checklist at `00d5bb4` reflects that later decision. The earlier pending wording is preserved in the `c896f48` revision.
- Task 03 implementation is **Completed, Approved**. Dan approved the contract and understanding report before implementation and separately approved recording the outcome. His 16 focused tests and all 160 full-suite tests passed, including the 144 earlier cases. Both commands exited `0` with no failures, errors or skips. The coding agent reviewed the implementation and matched all three file fingerprints to the handoff. [Task 03 verification report](task-03/task_completed_summary.md)
- Dan explicitly accepted Task 03 after the verification report and checklist update.
- Task 04 implementation is **Completed, Accepted**. Dan approved the contract and understanding report before implementation and separately approved recording the outcome after the report. His 18 focused tests and all 178 full-suite tests passed, including all 160 earlier cases. Both commands exited `0` with no failures, errors or skips. The coding agent reviewed the decoder extraction and protocol compatibility and matched all four file fingerprints to the handoff. Dan explicitly accepted Task 04 after the records were updated. [Task 04 verification report](task-04/task_completed_summary.md)
- Task 05 implementation is **Completed**. Dan approved the contract, then separately authorized implementation against the understanding report. The 18 focused tests and all 196 full-suite tests passed locally, retaining all 178 baseline tests. PR #2 passed all checks and all 196 tests at checkout `b48fe5191f0abc74b29f46f0090de88ae0284656`, with both Python file fingerprints matching the reviewed implementation. [Task 05 verification report](task-05/task_completed_summary.md)
- Task 05 planner review. The planner independently reviewed Task 05 and recommended acceptance, as confirmed by Dan.
- Task 05 acceptance. Dan explicitly accepted Task 05 and authorized updates to both Module 02 records.
- Task 06 implementation is **Completed**. Dan authorized implementation against the understanding report for contract revision 1. The evaluator returns ready, blocked and completed IDs in plan order and rejects inconsistent progress. Dan’s focused run passed D01–D16, and all 212 tests passed in the full local run. PR #3 passed all four phases and all 212 tests at merge checkout `989506c60de613c03dea0535ebf1e12d74de1176`. Both Python file fingerprints matched the reviewed implementation, and comparison of the hosted test IDs confirmed that all 196 baseline tests were retained. [Task 06 verification report](task-06/task_completed_summary.md) [GitHub Actions job](https://github.com/danishshaikh06/Moonlight/actions/runs/52709367144/job/163127519675?pr=3)
- Task 06 planner review. The planner independently reviewed Task 06 and recommended acceptance, as confirmed by Dan.
- Task 06 acceptance. Dan explicitly accepted Task 06 and authorized updates to both Module 02 records.
- Task 07 implementation is **Completed**. Dan approved implementation against the understanding report for contract revision 1. Short-term memory retains the latest 16 public tool attempts per run, preserves verified progress after eviction and builds requests with current grants and the original token limits. Dan’s focused run passed H01–H18, and all 230 tests passed in the full local run. PR #5 passed all four phases at merge checkout `9e817ad02d62642a82f815ff91590051cf594535`. Both Python file fingerprints matched, and the hosted run retained all 212 baseline test IDs and added exactly H01–H18. [Task 07 verification report](task-07/task_completed_summary.md) [GitHub Actions job](https://github.com/danishshaikh06/Moonlight/actions/runs/52757780300/job/163290495647?pr=5)
- Task 07 planner review. The planner independently reviewed Task 07 and recommended acceptance, as confirmed by Dan.
- Task 07 acceptance. Dan explicitly accepted Task 07 and authorized updates to both Module 02 records.
- Task 08 implementation is **Completed**. Dan approved implementation against the understanding report for contract revision 1. The in-process store shares explicitly approved facts across runs for the same project and registered agent. Requests can opt in to a fresh snapshot under the destination run’s token budget. Dan’s focused run passed K01–K16 and the full local run passed all 246 tests. PR #6 passed setup and all four phases with zero type warnings at merge checkout `c5dda78611b58db2434f96e2ed84153debb98c5e`. The three Python file fingerprints matched, and all 230 baseline test IDs were retained alongside K01–K16. [Task 08 verification report](task-08/task_completed_summary.md) [GitHub Actions job](https://github.com/danishshaikh06/Moonlight/actions/runs/52762947473/job/163308068054?pr=6)
- Task 08 planner review. Dan confirmed that the planner independently reviewed Task 08 and recommended acceptance.
- Task 08 acceptance. Dan explicitly accepted Task 08 and authorized updates to both Module 02 records.
- Task 09 implementation is **Completed**. Dan approved implementation against the understanding report for contract revision 1. The per-run budget limits model and tool attempts by steps, reserved tokens, estimated cost, elapsed time, and consecutive identical tool proposals. It preserves charges after failed calls and records the first denial. The duration limit applies at admission. Dan’s B01–B18 and full-suite runs passed with exit `0`. PR #7 passed setup and all four phases at merge checkout `8487f29e6545402f95a7936c883d3aeeac8e0fb6`, with zero type warnings. Both Python file fingerprints matched, and all 264 tests passed, including all 246 baseline IDs and B01–B18. [Task 09 verification report](task-09/task_completed_summary.md) [GitHub Actions job](https://github.com/danishshaikh06/Moonlight/actions/runs/52768474101/job/163326848653?pr=7)
- Task 09 planner review. Dan confirmed that the planner independently reviewed Task 09 and recommended acceptance.
- Task 09 acceptance. Dan explicitly accepted Task 09 and authorized updates to both Module 02 records.
- Task 02 history clarification. The earlier approval entry records the decision at the time of that update. The Task 03 and Task 04 contracts record Dan’s subsequent explicit acceptance when he requested Task 03. [Task 03 contract](task-03/task.md) · [Task 04 contract](task-04/task.md)
- Task 10 implementation is **Completed**. Dan approved implementation against the understanding report for contract revision 1. His checkpoint verified `requirements` followed by `verification`, with two matching task records, four model calls, two handler calls and six budget admissions. All 11 focused tests and 275 full-suite tests passed, and the supplemental example checks passed. PR #8 passed setup and all four check phases at merge checkout `fc220814379a53d17b2fd9c08c1dd8283bfb4903`, retaining all 264 baseline test IDs. [Task 10 verification report](task-10/task_completed_summary.md) · [GitHub Actions job](https://github.com/danishshaikh06/Moonlight/actions/runs/52931968397/job/163876775931?pr=8)
- Task 10 planner review. Dan confirmed that the planner reviewed Task 10 and recommended acceptance.
- Task 10 acceptance. Dan explicitly accepted Task 10 and authorized updates to both Module 02 records.
- Task 11 implementation is **Completed**. Dan approved implementation against the understanding report for contract revision 1. The agent loop reports completion, blockage, failure, budget denial and cancellation with verified step IDs and retained budget charges. Cancellation propagates with evidence available at the immediate loop boundary after budget setup. Duration is checked at admission, and an interrupted write can survive without verifying its step. Dan’s 29 focused tests and all 293 full-suite tests passed. The checkpoint confirmed `requirements` and `verification`, two matching records, four model calls, two handler calls and six admissions. PR #9 passed setup and all four phases at merge checkout `bb4a74d4752fceed8427d1e5e9ee78cc4859f541`, with zero type warnings and all 275 baseline test IDs retained. [Task 11 verification report](task-11/task_completed_summary.md) · [GitHub Actions job](https://github.com/danishshaikh06/Moonlight/actions/runs/52938142409/job/163897343340?pr=9)
- Task 11 planner review. Dan confirmed that the planner reviewed Task 11 and recommended acceptance.
- Task 11 acceptance. Dan explicitly accepted Task 11 and authorized updates to both Module 02 records.
