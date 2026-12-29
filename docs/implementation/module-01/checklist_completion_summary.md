# Moonlight · Module 01 · LLM basics for agents

**Checklist status — COMPLETED · 9 of 9 tasks accepted**  
**Module review — Awaiting Dan’s approval of closeout and progression**  
[Locked checklist · Revision 1](checklist.md) · [Reviewed GitHub revision 38a6183](https://github.com/danishshaikh06/Moonlight/tree/38a6183172355961a85ad49a1b963827a369152d)

## What Moonlight can now do

Moonlight can process one simulated tool decision offline. The application supplies a role, task context, token budget, current permissions and trusted handlers. The worker sees a scoped request. Only a tool advertised in that request and still authorized at execution can run. The caller receives a status-only acknowledgment or a fixed error. Handler data stays internal.

The final review found no blocking defects within the locked scope. Dan accepted Task 09 after the independent review. The earlier record of permission to update documentation is distinct from that acceptance. No additional assignment or progression is authorized by this report.

## Integration evidence against the locked demonstration

| Promised behavior | Evidence from the reviewed implementation and Dan’s reported tests |
|---|---|
| Build a scoped request and enforce the budget before the responder | M01–M14 and U01–U02, U18. With 100 tokens and 20 reserved, 80 fit and 81 stopped before the responder. |
| Process one valid simulated decision | U01 observed a grant read, one count, one response, a fresh grant read and one typed handler invocation. The response was `{"ok":true}`. |
| Reject hidden, forged or revoked authority | U03–U05 and U13. Altering the offered tools after request construction did not expand authority. Revocation prevented handler entry. |
| Reject malformed decisions and invalid arguments | U06–U10 exercised duplicate keys, nonfinite numbers, malformed envelopes, the 65,536-character boundary and schema checks. Rejections returned INVALID_ARGUMENTS. |
| Bound failures and preserve cancellation | U11–U12 and U14–U18. Handler failures returned TOOL_FAILED without replay. Trusted callback errors and cancellation propagated. Concurrent turns kept independent state. |

The [turn implementation](https://github.com/danishshaikh06/Moonlight/blob/97b64a872eae906136300f1b34e0a84a547d8168/src/moonlight/tool_turn.py) and [integration tests](https://github.com/danishshaikh06/Moonlight/blob/97b64a872eae906136300f1b34e0a84a547d8168/tests/test_tool_turn.py) demonstrate the connection across components. TOOL_UNAVAILABLE covers hidden, unknown and denied tools. This result gives no evidence that a task was persisted.

## Verification and approval history

Dan’s final reported run passed **118 of 118** tests, including 100 earlier cases and 18 new integration cases. The focused run passed **18 of 18**. Both exited 0 with zero failures, errors or skips. The focused cases are included in the full total. The planner reviewed the source, changes and evidence without executing project tests. All three Task 09 implementation and test fingerprints matched the committed files. Local uncommitted state was not inspected.

Dan approved the nine-task reconciliation as Revision 1 on 28 December 2026. It superseded earlier eight-task estimates and preserved Tasks 01–07. Tasks 08 and 09 separately covered request construction and integration. Both received explicit acceptance after review. No later scope revision was identified. The original task record follows. Its opening reference to seven tasks concerns Tasks 01–07.

## Task outcomes and original approval record

Dan authorized recording these seven tasks together. [Locked checklist, Revision 1](checklist.md) records Tasks 01–06 as accepted in the prior planning record and Task 07 as explicitly accepted by Dan after review. The linked task reports record the separate implementation approvals, reviewed file versions, and verification evidence.

| Task | Delivered functionality and principal files | Dan’s verification | Recorded status and acceptance |
| --- | --- | --- | --- |
| 01 | Added strict `CreateTaskArgs` validation in `src/moonlight/schemas.py`, declared and locked Pydantic, and added `tests/test_create_task_args.py`. | T01–T12 passed. The report infers exit code `0` from `unittest` reporting `OK`. [Evidence](task-01/task_completed_summary.md) | COMPLETED · Accepted |
| 02 | Added `create_task_args_json_schema` in `src/moonlight/schemas.py` and tests for validation-mode export, mutation isolation, and error propagation in `tests/test_create_task_args_json_schema.py`. The runtime validator still checks blank text. | S01–S10 passed. The combined run passed 22 tests. Both commands exited `0`. [Evidence](task-02/task_completed_summary.md) | COMPLETED · Accepted |
| 03 | Added the frozen tool specification and read-only registry in `src/moonlight/tool_registry.py`, with exact lookup and metadata tests in `tests/test_tool_registry.py`. The registry is process-local and protects against ordinary assignment. | R01–R11 passed. The full run passed 33 tests. Both commands exited `0`. [Evidence](task-03/task_completed_summary.md) | COMPLETED · Accepted |
| 04 | Added async dispatch in `src/moonlight/tool_dispatcher.py` and its offline tests in `tests/test_tool_dispatcher.py`. The dispatcher validates arguments before invoking the trusted handler once per call. Deduplication across calls remains outside this contract. | D01–D15 passed. The full run passed 48 tests. Both commands exited `0`. [Evidence](task-04/task_completed_summary.md) | COMPLETED · Accepted |
| 05 | Added exact permission checks in `src/moonlight/tool_dispatcher.py` and permission tests in `tests/test_tool_dispatcher.py`. Denials precede argument validation and binding lookup. The application supplies fresh grants. | All 27 focused tests, including P01–P12, passed. The full run passed 60 tests. Both commands exited `0`. [Evidence](task-05/task_completed_summary.md) | COMPLETED · Accepted |
| 06 | Added `dispatch_tool_result` in `src/moonlight/tool_dispatcher.py` and E01–E14 in `tests/test_tool_dispatcher.py`. The result API classifies failures by stage and propagates cancellation. A failure result does not establish rollback or retry safety. | All 41 focused tests and all 74 full-suite tests passed. Both commands exited `0`. The malformed metadata and unexpected validator fallbacks were reviewed by inspection. [Evidence](task-06/task_completed_summary.md) | COMPLETED · Accepted |
| 07 | Added `serialize_tool_result` in `src/moonlight/tool_dispatcher.py` and J01–J12 in `tests/test_tool_dispatcher.py`. It emits status-only success or a canonical failure and keeps handler data internal. | All 53 focused tests and all 86 full-suite tests passed. Both commands exited `0`. [Evidence](task-07/task_completed_summary.md) | COMPLETED · Accepted |
| 08 | Added the scoped request builder in `src/moonlight/model_request.py` and tests in `tests/test_model_request.py`. Shared exact permission checks through `src/moonlight/tool_registry.py` and `src/moonlight/tool_dispatcher.py`. The builder counts the full permission-filtered request and rejects budget overflow. Token accounting depends on the supplied counter. | M01–M14 and all 100 full-suite tests passed. Both commands exited `0` with no failures, errors or skips. [Evidence](task-08/task_completed_summary.md) | COMPLETED · Accepted |
| 09 | Added the offline turn in `src/moonlight/tool_turn.py` and its tests in `tests/test_tool_turn.py`. Promoted `ToolHandler` and `tool_failure` in `src/moonlight/tool_dispatcher.py` for reuse. The turn decodes one bounded decision, requires original visibility and fresh authorization, and returns a safe result after at most one handler call. Verification used a local fixture and in-memory handlers. | U01–U18 and all 118 full-suite tests passed. Both commands exited `0` with no failures, errors or skips. The coding agent reviewed the implementation and matched file fingerprints to the test handoff. [Evidence](task-09/task_completed_summary.md) | COMPLETED · Accepted |

Dan separately approved Task 08 implementation after reviewing the contract and understanding report. Dan approved this checklist update after the Task 08 completion report was written.

Dan approved Task 09 implementation after reviewing its contract and understanding report, then separately approved recording the outcome after the completion report was written.

## Remaining limitations and risks

- The responder and handler are local fixtures. Live provider behavior, actual provider token accounting, persistent task creation and the repeating agent loop remain unverified and outside this checklist.
- Trusted application code still owns identity, project scope, prompt selection, fact filtering and permission issuance. Filtering a tool list does not authenticate the caller or isolate Python code.
- A handler can have side effects before failure. One invocation per turn provides no cross-turn deduplication, rollback or safe retry guarantee.
- Status-only success does not provide an identifier for a follow-up operation. Additional model-visible fields need an approved disclosure contract.
- The historical Task 01 exit code was inferred. Task 06’s two exceptional fallback paths were inspected only. These distinctions are preserved in the task records.

## Decision Approved

This Checklist Summary is approved by Dan 