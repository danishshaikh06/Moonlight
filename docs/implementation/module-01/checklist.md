# Moonlight · Module 01 · LLM basics for agents

**LOCKED · Revision 1 · 9 tasks**  
Dan approved the nine-task reconciliation and proceeding with Task 08 planning on 28 December 2026. The lock covers order and scope only. It does not authorize coding, report updates or task acceptance.

**Evidence.** GitHub main at [88006cc](https://github.com/danishshaikh06/Moonlight/tree/88006cc102b2458b7de0eb14648676d9d1bbc0fb) contains the first seven contracts and reports. The prior planning record identifies Tasks 01–06 as accepted. Dan explicitly accepted Task 07 following its review. This is the first reconciled list supplied here. Earlier eight-task estimates and historical task records remain unchanged.

## Objective

Build a scoped model request and process one proposed tool call through validation, authorization, execution and controlled disclosure. Start from the existing Python package and verified tool components. Finish with an offline demonstration using a model-response fixture and a test handler.

| ID | Approved outcome | Builds on | Verification | State |
|---|---|---|---|---|
| 01 | Validate create_task arguments with Pydantic | Python package | Invalid fields fail and valid inputs retain their values | Accepted |
| 02 | Generate the argument JSON Schema | 01 | The exported shape agrees with the model | Accepted |
| 03 | Register tool metadata and permissions | 01–02 | Exact lookup yields the expected definition | Accepted |
| 04 | Dispatch typed calls to trusted handlers | 03 | Valid calls invoke once, invalid calls never invoke | Accepted |
| 05 | Enforce application-supplied permissions | 04 | Denied calls stop before validation and binding lookup | Accepted |
| 06 | Return standardized tool errors | 05 | Failures reflect the stage that raised them | Accepted |
| 07 | Serialize outcomes without exposing handler data | 06 | Only the four approved JSON outcomes leave the formatter | Accepted |
| 08 | Build a provider-independent request with a role prompt, scoped context, permission-filtered tools and an input budget | 01–05 | Two roles receive different context and tools. Oversized input is rejected. [Verification report](task-08/task_completed_summary.md) | Accepted |
| 09 | Integrate one model-response fixture with the request, dispatcher and serializer | 01–08 | Decode one decision, authorize, invoke once or reject, and return safe JSON. [Verification report](task-09/task_completed_summary.md) | Accepted |

Dan approved Task 08 implementation after reviewing the contract and understanding report. After verification and the completion report, Dan separately approved updating the checklist records.

Dan approved Task 09 implementation after reviewing its contract and understanding report. The coding agent reviewed the implementation against the contract and Dan’s test results. Dan separately approved recording the outcome after the completion report was written.

## Completion demonstration

Dan runs the offline tests. Show a scoped request, one valid simulated tool decision, one invocation and a status-only response. Demonstrate that a forged or unauthorized decision cannot run a tool, and that malformed inputs and execution errors yield the appropriate outcomes. Demonstrate budget rejection before model use. Record evidence and limitations for every accepted task.

Excluded from this lock are live providers, a repeating agent loop, issuing authority, scheduling dependent tasks and persistent task creation. Further additions or reordering require Dan’s explicit approval. Preserve the revision history and distinguish authorization to edit records from acceptance of work.
