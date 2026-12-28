# Moonlight · Module 01 · Task 07 of 08
# Serialize tool outcomes without disclosing handler data

**Proposal for Dan’s review.** Approving the plan authorizes the understanding stage only. Read AGENTS.md. Write only the understanding report, end the turn and wait for Dan’s separate implementation approval.

## 1. Task overview

Add one synchronous formatter for an already completed dispatch. A future agent loop needs to know whether an operation succeeded without automatically receiving everything the handler returned. Produce one of four compact JSON strings. No handler fields are approved for disclosure in this task.

The planning baseline is [Moonlight main at 5667529](https://github.com/danishshaikh06/Moonlight/tree/56675298358901bc299f4355496e1117edda4d88). Task 06 is accepted. Its report records 41 focused and 74 total passing tests. These are prior results only. The original Task 07 checklist entry could not be verified. This proposed scope addresses the specific output-policy gap recorded in Task 06. Dan must approve this choice.

## 2. Objective and purpose

dispatch_tool_result deliberately preserves a successful dictionary by identity. Its contents may include private notes, instructions from an external system, large objects, cyclic references or non-JSON values. Passing that object to a model would surrender control over disclosure. Give the future caller a bounded acknowledgment while preserving the original data for trusted application code.

For example, a successful test handler may return an internal reference and a private note. The model-facing string must be exactly `{"ok":true}`. This reports handler success only. It makes no claim about persistence, a task ID or external side effects.

## 3. Scope of implementation

Modify the existing dispatcher module and its tests. Add one public formatter and its documentation. Keep the raw and structured dispatch APIs, registry, schemas and all existing callers unchanged. Exercise the complete path offline with real dispatch and local handlers.

No actual model call, prompt, provider message, operational task creation, persistence, CLI change, permission change, audit pipeline or automatic retry. The formatter is a reusable output boundary. Connecting it to a provider requires a later approved task.

## 4. What to do

- Accept only the internal ToolCallResult contract from Task 06. Return a JSON string for each valid outcome.
- For success, expose only the literal Boolean status. Do not consult any payload fields.
- For failure, accept only the existing canonical code and message pairs. Rebuild them from the existing trusted definitions. Never interpolate input into output.
- Reject malformed internal envelopes with one fixed local error. Preserve genuine tool failures as data.
- Prove through tests that formatting neither invokes a tool nor mutates its outcome.

## 5. How to do it

**Before approval** read sections 7–8. Inspect git status --short, git diff, git diff --cached, untracked files and applicable instructions. Search for ToolCallResult, dispatch_tool_result, existing tool serialization and any consumer that already exposes results. Record discrepancies. Write only task_summary.md and stop.

**After separate implementation approval** recheck the working tree and follow this sequence.

1. In src/moonlight/tool_dispatcher.py import standard-library json. Place serialize_tool_result after dispatch_tool_result. Reuse ToolCallResult, the existing _ERROR_MESSAGES table and _failure factory in the same module. Do not export private helpers elsewhere.
2. Validate the outer shape using section 11. Check the exact built-in dict type and length before inspecting keys. Verify both keys are exact built-in strings before doing keyed lookups. Check the discriminator by identity. Guard missing keys explicitly. Never rely on truthiness or TypedDict alone.
3. For success require an exact built-in dict under result. Only inspect its type. Construct a new dictionary containing the single literal ok flag. Do not traverse, copy, measure or stringify the result payload.
4. For failure apply the same two-key guard to error. Require plain string code and message. Resolve a canonical code from the existing three-entry table. Match exactly and case-sensitively. Compare the supplied message to the canonical message. Use the canonical key with _failure to build a fresh failure. Do not return the caller’s error object. Iterating the three trusted pairs is sufficient and keeps the key typed.
5. Serialize only the newly constructed public dictionary via json.dumps with compact separators, ensure_ascii=True and allow_nan=False. Preserve the insertion order in section 11. No sorting, newline, byte encoding or custom encoder. Use a single encoding step per valid call.
6. Emit the fixed ValueError in section 13 for a malformed envelope. A small private shape predicate is acceptable to share the two dictionary checks. No other public interface is required.
7. Document trust assumptions, exact outcomes, failure semantics and the absence of payload fields in the function docstring. Write section 15 tests. Review the diff manually and hand Dan the commands. Do not execute them.

## 6. What NOT to do

- Never encode the raw outcome and redact it afterward. No recursive scrubber, field blacklist, truncation, repr, default=str, object conversion, schema dumping or copying the handler dictionary.
- Do not disclose task IDs, descriptions, handler keys, error diagnostics, grants, names, payload size or free-form messages. No special case for create_task.
- Do not add a third execution path. No dispatch inside the formatter, handler invocation, revalidation of original arguments, permission lookup, retries or fallback execution.
- Do not duplicate the production error table, invent a fourth failure code, silently coerce malformed values or accept numeric stand-ins for booleans.
- Do not add a policy registry, provider adapter, framework, dependency, config flag, mock, new package or generalized serialization layer.
- No changes to original test assertions, previous task reports, CLI, lockfile or unrelated files. No installation, CI, branches, worktrees, staging, commits, pushes or GitHub mutations.

## 7. Existing files and components to inspect

| Repository path | Review purpose |
|---|---|
| AGENTS.md and relevant nested instructions | Role boundaries, approval sequence, testing and evidence rules |
| docs/implementation/module-01/task-01/ through task-06/ | Prior completion reports, especially Task 05 permission ordering and Task 06 contract, summary and remaining limitations |
| src/moonlight/tool_dispatcher.py | ToolSuccess, ToolFailure, ToolErrorCode, ToolCallResult, _ERROR_MESSAGES, _failure, dispatch_tool and dispatch_tool_result |
| tests/test_tool_dispatcher.py | ToolDispatcherTests, RecordingHandler, VALID_PAYLOAD, CREATE_GRANTS, WAIT_TIMEOUT, three failure fixtures, E01 and E08–E13 |
| src/moonlight/tool_registry.py and src/moonlight/schemas.py | Registered create_task, required permission and real validation behavior for integration cases |
| src/moonlight/__init__.py, pyproject.toml and uv.lock | CLI boundary, Python and dependency compatibility |

The baseline has a single create_task specification with tasks:create and no approved handler output fields. If a newer checkout introduces a competing serializer or an approved output schema, report the overlap before changing anything. Do not overwrite local work.

## 8. Files expected to be created or modified

All paths start at the Moonlight repository root. Only one new directory is required.

| Directory | File | Owner and timing |
|---|---|---|
| docs/implementation/module-01/task-07/ | task.md | Dan creates the directory and places this approved contract here. Coding agent reads only. |
| docs/implementation/module-01/task-07/ | task_summary.md | Coding agent creates before implementation and stops. |
| src/moonlight/ | tool_dispatcher.py | Modify after explicit implementation approval. |
| tests/ | test_tool_dispatcher.py | Modify after explicit implementation approval. |
| docs/implementation/module-01/task-07/ | task_completed_summary.md | Coding agent creates at evidence review or a documented blocker, then stops. |

No deletions or placeholder reports. Preserve existing review history. If a record already exists, establish the pending stage with Dan.

Write eleven short bullets in task_summary.md covering the objective, observable functionality, approach, existing files to modify, new files, engineering practices, exclusions, tests and commands for Dan, expected results, concerns and proposed deviations. Explain why formatting cannot execute a handler and why a local contract violation cannot be treated as a failed tool execution. Write “None” where applicable. End with **Awaiting Dan’s approval to implement this task.** End the turn. If corrected, revise only this summary and stop again.

## 9. Architectural requirements

**Decision for review.** Use a status-only success acknowledgment by default. This preserves Task 06’s internal result identity and separates execution from disclosure. No approved task-service response schema exists from which to select a public identifier. A future tool that needs model-visible values will require an explicit field contract and tests. Until then this formatter cannot support a follow-up operation requiring a returned ID.

Keep this small function alongside the result types so it can reuse the fixed failure definitions without a second source of truth or cross-module private imports. A future caller awaits dispatch_tool_result once, retains the internal outcome and passes that outcome to serialize_tool_result. A caller must never execute both dispatch entry points to obtain two views.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Prefer direct shape checks and one JSON encoding step. Extract only repeated logic. Keep work independent of payload depth and size.
- **Architecture.** Keep execution, authority and presentation separate. Preserve one-way imports and explicit inputs. No global per-request state or circular dependencies.
- **Code quality.** Use descriptive names, Python 3.11-compatible type annotations and explicit failures. No unexplained constants or unused imports. Explain the disclosure choice in the docstring. Avoid comments that merely restate code.
- **Maintainability.** Follow local conventions. Preserve previous functionality and test names. Keep changes confined to the approved paths. Avoid premature optimization and unrelated formatting.
- **Security.** Use only approved output fields and trusted text. Never hardcode credentials, log internal contents, evaluate instructions inside results or weaken authorization. Use invented sentinels.
- **Testing.** Exercise the real formatter, registry, validator and dispatcher. Use meaningful exact assertions and real in-memory handlers. Avoid mocking the behavior under review. Keep prior assertions intact.
- **Change management.** Inspect before editing, protect existing work and explain significant deviations. Pause for Dan’s approval before any scope, architecture, dependency or interface change.

## 11. Required inputs and outputs

Signature only

```python
def serialize_tool_result(outcome: ToolCallResult) -> str
```

Input comes from trusted application wiring after dispatch_tool_result. This is not an endpoint for parsing client JSON or authenticating a result. The caller must pass the complete envelope, never the raw handler dictionary.

| Branch | Required exact input shape |
|---|---|
| Success | Plain dict with only ok and result. ok is True. result is an exact built-in dict with arbitrary contents. |
| Failure | Plain dict with only ok and error. ok is False. error is a plain dict with only code and message, both exact built-in strings matching a canonical pair. |

Require plain string keys on both envelope levels. Input key order does not matter. Do not validate keys inside a successful payload. The only valid output strings are the following four lines, one per call with no terminal newline.

```jsonl
{"ok":true}
{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}
{"ok":false,"error":{"code":"INVALID_ARGUMENTS","message":"Invalid tool arguments."}}
{"ok":false,"error":{"code":"TOOL_FAILED","message":"Tool execution failed."}}
```

The formatter returns str. A later transport owns encoding. Never put this JSON text inside a second JSON string in the formatter. No database operation, message ID, provider wrapper or external request.

## 12. Dependencies and integration requirements

Reviewed Python requirement ≥3.11, Pydantic ≥2,<3, locked Pydantic 2.14.4 and pydantic-core 2.50.5. Use only standard-library json and existing project types. No change to dependency resolution, environment, database or CLI. Keep tests offline under the existing unittest suite.

References for implementation decisions include [Python 3.11 JSON encoding](https://docs.python.org/3.11/library/json.html#json.dumps) and [OWASP guidance on model output handling](https://genai.owasp.org/llmrisk/llm052025-improper-output-handling/). The four strings above are a proposed Moonlight protocol.

## 13. Error handling requirements

- Malformed outer structure, unsupported discriminator, malformed nested error, non-dict success payload, unknown code or mismatched message must raise exactly ValueError with the sole argument “Invalid tool result”. No dynamic values or exception formatting. Guard types before membership and equality operations.
- A legitimate TOOL_FAILED outcome serializes normally. A formatter error happens after dispatch and cannot prove whether a handler wrote data. Never convert it into an execution result or use it to request a retry.
- Do not catch broad exceptions, hide unexpected encoder failures or swallow process-control signals. No custom encoder or logging. The projected objects contain only trusted literals.
- Existing authorization, validation, binding errors, raw exception identity and cancellation behavior remain unchanged. No formatter call exists when dispatch is cancelled before producing an outcome.

## 14. Security requirements

Treat handler data as opaque. It may contain instruction-like strings, credentials, internal URLs, hostile display methods, cyclic objects or non-finite floats. Only the outer success status is approved for release. Reject malformed failure messages even when the code is known. Do not print raw data or attach it to errors. The fixed text policy covers returned strings only. It cannot establish the authenticity of an envelope supplied by an untrusted caller or make arbitrary Python code safe. Keep all live integration disconnected.

## 15. Testing instructions

**Coding agent writes test code only. Dan runs all tests.** Add exactly twelve unittest methods with IDs J01–J12 to the existing ToolDispatcherTests. Use synchronous methods for pure formatting and async methods for dispatch cases. Use subTest for variants. Reuse fixtures without mutating shared dictionaries. Compare against the literal strings from section 11, independent of the production table. For valid cases assert exact str type, exact text and json.loads equality with the expected object. For invalid cases assert exact ValueError type and args equal to the one-element tuple containing “Invalid tool result”.

| ID | How to test | Expected evidence |
|---|---|---|
| J01 Basic success | Supply an empty result, then a populated dictionary containing ok=false, error, message and result. Reverse the outer insertion order. | Both yield exactly the status-only success string. No inner key can override status. |
| J02 Canonical errors | Use copies of all three Task 06 failure fixtures. Reverse the order of both envelope and error keys. | Each yields the corresponding canonical line, independent of input order. |
| J03 Private content | Nest invented private notes, multiline instructions, Unicode, URLs and distinct sentinel values in keys and values. | Success only. No sentinel, note, instruction or escaping artifact in the output. |
| J04 Opaque payload | Include a self-referential dictionary, a bytes value, a non-string key, NaN and a local object whose str and repr raise AssertionError. | Success only, no recursion or formatting failure. Self-reference and object identity remain intact. |
| J05 Invalid envelope | Pass None, string, bytes, list, empty dict, dict subclass, missing branch, extra field, both branches, swapped branches and a str-subclass envelope key. | Every invalid shape raises the fixed local error. No coercion, KeyError or output. |
| J06 Exact discriminator and payload | Try 0, 1, None, strings and a list for ok with otherwise appropriate keys. For True pass None, list and dict subclass as result. | All rejected including integer lookalikes. |
| J07 Malformed error structure | Use missing or extra inner keys, None, list, dict subclass, subclass key, integer code, list code, str-subclass code and non-string or str-subclass message. | Every case raises the fixed error. Unhashable inputs never leak TypeError. |
| J08 Failure content | Try unknown, lowercase and padded codes, swapped known messages, appended private text and an empty message. | Fixed error only. No input value in exception args. |
| J09 Repeatability and size | Format the same result twice with a large string such as 100,000 characters and a nested list. Alternate with an actual failure fixture. Check outer and inner identities and contents before and after. | Identical compact success both times, unchanged canonical failure, no mutation. Compare text directly without timing thresholds. |
| J10 Authorized integration | Await dispatch_tool_result once with VALID_PAYLOAD.copy(), CREATE_GRANTS and a RecordingHandler returning a private dictionary. Format the outcome twice. | Exactly one handler invocation with CreateTaskArgs, original inner result by identity and two identical success strings. |
| J11 Rejection integration | Through real dispatch try an unknown name, known tool with no grants, then an authorized invalid payload. Format each returned outcome. | First two outputs identical TOOL_UNAVAILABLE, last INVALID_ARGUMENTS. No handler invocation. |
| J12 Execution failure integration | Use an authorized handler that records entry then raises PermissionError containing a fake private marker. Format the returned outcome twice. | Both strings are canonical TOOL_FAILED without the marker. Exactly one invocation and no retry. |

Review the code for the absence of traversal, copying, logging, mutable shared per-call state and any dispatch in the formatter. J04 and J09 cover data-dependent risks. The synchronous function has no awaits or shared mutable request state. Existing E12–E13 cover cancellation and concurrent dispatch. Authentication, network failures, database consistency and concurrent writes have no new path in this task.

**Handoff for Dan** — From the Moonlight repository root in WSL, using uv and the compatible locked environment, run each command and capture its immediate exit code.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expected on this baseline are 53 focused and 86 total passing with exit 0 and no failures, errors or skips. The full count includes focused tests. Request IDs, counts, exit codes and sanitized failure details. Include working directory, revision, reviewed file fingerprints and expected results. Reconcile any discovery drift. Say **Awaiting Dan’s test results** and stop. Separate environment failures from code defects. Request fresh results after any affected changes.

## 16. Expected results and gains

The future loop can consume a bounded JSON outcome without handling raw Python objects. The application retains the complete internal result. Formatting an outcome repeatedly cannot execute the tool again. Unknown and denied tools remain indistinguishable in the returned text, and downstream execution failures remain distinct from invalid arguments.

## 17. Acceptance criteria

| Criterion | Required evidence |
|---|---|
| A. Four canonical JSON outputs only for supported envelopes | J01–J02 and exact contract comparison |
| B. No successful handler field disclosed or traversed | J03–J04, J09–J10 and source inspection |
| C. Malformed internal data rejected without echo | J05–J08 and review of fixed local failure paths |
| D. Real dispatch integration preserves authorization, classification, identity and invocation counts | J10–J12 and all existing D, P and E tests |
| E. Previous functionality and scope preserved | Dan’s focused and full evidence, review of allowed files, approvals and unchanged prior tests |

## 18. Completion checklist

- [ ] Dan approved the plan and separately approved the latest understanding report before implementation.
- [ ] Review tracked and untracked changes. Protect local work and confirm only section 8 paths changed for this assignment.
- [ ] Inspect all four outputs, malformed cases, data isolation, single invocation, previous assertions and lack of live integration.
- [ ] Match Dan’s results to the reviewed files. Distinguish manual review from executed evidence.
- [ ] In task_completed_summary.md record functionality, approach, each created, modified or deleted file and its purpose.
- [ ] Map A–E to evidence. Include edge cases, security, regression results, deviations with reasons and approval, bugs, limitations, unverified behavior and technical debt.
- [ ] Select exactly one status under AGENTS.md from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required evidence prevents completion.
- [ ] Stop after the report. Do not start Task 08 or checklist closeout.

## 19. Known constraints and assumptions

Dan is reviewing the proposed status-only success policy, strict internal shape validation, fixed local ValueError and placement in the existing dispatcher module. No model receives data during this task. The design cannot supply follow-up identifiers, guarantee rollback, authorize a retry or validate that a task was persisted. Treat any newly discovered approved output schema or conflicting checkout as a planning discrepancy and raise it before implementation.
