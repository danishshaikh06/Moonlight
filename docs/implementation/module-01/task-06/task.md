# Moonlight · Module 01 · Task 06 of 08
# Standardize tool errors without hiding cancellation

**Proposed contract for Dan’s review.** Approval of the plan authorizes only the understanding report. Follow AGENTS.md. End the turn after writing that report. Wait for Dan’s separate approval before editing code.

## 1. Task overview

Give the future agent loop a predictable result for one decoded tool request. Add an opt-in async entry point beside the existing dispatcher. It must distinguish an unavailable tool, rejected arguments and an execution failure without exposing an exception or allowing an unauthorized operation.

Baseline reviewed on [main at 9abf610](https://github.com/danishshaikh06/Moonlight/tree/9abf610010b1320ecb6d0c88a5856a56a1536476). Task 05 was accepted. Its report records 27 focused and 60 total passing tests. Those counts describe the baseline only. The module checklist was unavailable at docs/implementation/module-01/checklist.md. This scope follows Task 04’s handoff and Task 05’s outstanding error boundary.

## 2. Objective and purpose

A handler can raise KeyError while reading its own data or ValidationError while processing a downstream response. D12 already exercises this. Catching either around the entire dispatcher could tell the model to change a valid request or repeat an operation that already ran. Classify errors at their source. Keep the low-level interface useful for debugging and preserve its exception identity.

## 3. Scope of implementation

Modify two existing Python files after approval. Create only the two stage reports beside this contract. Cover one in-process, decoded request and offline test handlers. The result is an internal application contract. Only its failure branch is safe by construction for later error presentation. A successful handler payload still needs a tool-specific disclosure and serialization policy before external use.

No production callers, provider integration, success sanitization, agent loop, database, migrations, authentication changes, retry policy, logging infrastructure or deployment.

## 4. What to do

1. Preserve dispatch_tool and all D01–D15 and P01–P12 behaviors.
2. Add dispatch_tool_result with the same inputs and a discriminated success or failure dictionary from section 11.
3. Share the actual authorization, validation and invocation code. Execute each applicable stage once. Never call both entry points for the same request.
4. Return only the three approved fixed error pairs. Propagate cancellation and process-control signals. Do not retry.
5. Add E01–E14 to the existing dispatcher test file. Retain every prior test and assertion.

## 5. How to do it

**Understanding stage.** Read the contract and section 7 files. Inspect git status --short, git diff, git diff --cached and untracked files. Search for dispatcher import aliases, call sites, existing result types and competing error adapters. Record conflicts, write only task_summary.md and stop.

**After explicit approval.** Recheck the checkout. Keep the work in moonlight.tool_dispatcher. Use the existing _ToolHandler and _is_permission_string. Import ToolSpec from the registry and use the installed Pydantic BaseModel and ValidationError. Use standard typing features for section 11.

1. Extract the existing logic into three small private functions. Preserve existing exceptions and messages. Keep TOOL_REGISTRY lookup in this module so the approved P10 test still exercises it.
   - _resolve_authorized_tool(tool_name: str, granted_permissions: frozenset[str]) -> ToolSpec. In order, check exact name type, index the registry once, check grant container and members, check requirement metadata, then require exact membership. Return the existing spec. Do not touch arguments or bindings.
   - _validate_arguments(spec: ToolSpec, arguments: dict[str, Any]) -> BaseModel. Preserve the exact dictionary guard and one spec.args_model.model_validate call.
   - Async _invoke_handler(tool_name: str, validated_arguments: BaseModel, handlers: Mapping[str, _ToolHandler]) -> dict[str, Any]. Keep the single mapping lookup, callable check and one direct await. Return the original object. Pass only the model to the handler.
2. Have dispatch_tool call those functions in order without conversion or extra error handling. No signature or return changes. Preserve the identity of handler exceptions, including KeyError and ValidationError.
3. Add the typed result shapes. Use a private _failure(code: ToolErrorCode) -> ToolFailure helper to build a fresh outer and inner dictionary from the closed message table. No exception or free-form message parameter. Keep the mapping local to the module and never return shared mutable error objects.
4. Implement dispatch_tool_result as three short, sequential stages using the same functions. Keep each exception handler scoped to exactly one stage. Follow section 13. The invocation stage includes the mapping lookup, call and await. Return immediately on rejection. Do not wrap dispatch_tool in one exception classifier.
5. Check the returned value at the new boundary only. Accept an exact built-in dict, including an empty one. Nest it by identity under result. For other types, including dict subclasses, return TOOL_FAILED. Never copy, inspect nested keys, merge or serialize a successful payload here.
6. Document both entry points, the trusted keywords, the internal-only success data and cancellation. Update tests, manually inspect every changed line, then hand Dan the commands. Wait before closing the task.

## 6. What NOT to do

- Do not duplicate registry resolution, grant checks, schema validation or handler lookup. Do not rerun the request to discover where it failed.
- Do not classify by exception text, traceback, class name strings, stack inspection or guesses about handler side effects.
- Do not call str, repr, errors, json or model_dump on an exception to form a response. Never echo arbitrary messages, arguments, grant names, tool names, raw error details or traces.
- No broad catch across all stages. Never catch BaseException. Never translate cancellation, suppress shutdown, spawn background tasks, use shielding, add timeouts to production calls or retry.
- No new dependencies, generic result framework, base exception hierarchy, provider-specific response formats, status codes, mutable request state or unrelated refactors.
- Do not change previous approvals, test fixtures’ semantics, schema, registry, CLI, dependencies or earlier documentation. No branches, worktrees, staging, commits, pushes, PRs or GitHub edits. Dan runs tests.

## 7. Existing files and components to inspect

| Repository path | What to verify |
|---|---|
| AGENTS.md and any applicable nested instructions | Gates, Git restrictions, evidence and report rules |
| docs/implementation/module-01/task-01/ through task-05/ | Read prior completion reports, Task 04 and 05 contracts and approvals. Preserve any local records. |
| src/moonlight/tool_dispatcher.py | Exact checks, keyword-only inputs, trusted grants, direct await and current error wording |
| src/moonlight/tool_registry.py | Frozen ToolSpec, TOOL_REGISTRY and tasks:create requirement |
| src/moonlight/schemas.py | CreateTaskArgs strict fields, forbidden extras, bounds and custom blank-text checks |
| tests/test_tool_dispatcher.py | ToolDispatcherTests, RecordingHandler, VALID_PAYLOAD, CREATE_GRANTS, WAIT_TIMEOUT, D12–D15, P07–P12 |
| src/moonlight/__init__.py, pyproject.toml, uv.lock | CLI boundary, supported Python, locked libraries and test setup |

If an equivalent adapter exists or checkout changes invalidate this plan, identify the overlap in the understanding report. Preserve local edits and request a scope decision before changing any additional path.

## 8. Files expected to be created or modified

All paths start at the Moonlight repository root. Only the task directory is new.

| Directory | File | Owner and stage |
|---|---|---|
| docs/implementation/module-01/task-06/ | task.md | Dan creates the directory and places this approved contract here. Read only for coding agent. |
| docs/implementation/module-01/task-06/ | task_summary.md | Coding agent creates during understanding, then stops. |
| src/moonlight/ | tool_dispatcher.py | Modify existing file after separate approval. |
| tests/ | test_tool_dispatcher.py | Modify existing file after separate approval. |
| docs/implementation/module-01/task-06/ | task_completed_summary.md | Coding agent creates after evidence review or for a documented blocker. Stop afterward. |

No deletions, new packages or placeholder reports. If a report exists, preserve review history and establish the pending stage.

Write eleven short bullets in task_summary.md covering objective, observable functionality, approach, existing files to modify, new files, practices, exclusions, tests and Dan’s commands, expected results, concerns and proposed deviations. Explain why D12 rules out a blanket exception mapper and why unknown and denied calls share a response. Use “None” where appropriate. End with **Awaiting Dan’s approval to implement this task.** After corrections revise only that report and stop again.

## 9. Architectural requirements

**Decision for Dan.** Keep two entry points over one implementation of each stage. The raw API retains diagnostic fidelity. The result API gives the future loop a stable way to branch without inspecting Python exceptions. Three shared helpers keep the exception boundaries explicit. Both entry points must use the same order. D/P and E tests protect against divergence.

Use one public failure for unknown and unauthorized tools to avoid explicitly revealing registry membership. This offers no timing guarantee. Invalid grant snapshots and corrupt registry metadata are trusted application failures. Handle them as TOOL_FAILED. Only a well-formed, authorized request can receive INVALID_ARGUMENTS.

A handler may write data and then fail. TOOL_FAILED makes no claim about rollback, completion or safe retry. Any future retry requires an independent idempotency decision. The wrapper deliberately discards raw diagnostics from its return. Observability is a separate design decision.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Keep each stage focused. Reuse existing logic verbatim where possible. Use one error factory and a closed vocabulary. Avoid speculative abstractions.
- **Architecture.** Keep dispatcher → registry → schemas dependencies one-way. Keep trusted inputs explicit. Avoid global per-call storage, circular imports and hidden fallbacks.
- **Quality.** Use descriptive names, typed signatures, fixed messages and clear control flow. Explain only the subtle error boundaries. Remove unused imports and dead code introduced by this work.
- **Maintainability.** Preserve style and existing raw behavior. Document the new public function and internal success limitation. Avoid unrelated formatting and premature optimization.
- **Security.** Preserve server-side least privilege. Keep secrets out of code, logs and tests. Use invented sentinels. Treat model data as untrusted. Never derive authority from a payload.
- **Testing.** Use real registry, validators and local handlers. Verify effects as well as values. No new mocks, new registry patches or weakened tests. Keep the previously approved P10 unchanged.
- **Change control.** Protect Dan’s edits. Review tracked and untracked changes. Explain material deviations and wait for approval before changing API, scope, architecture or dependencies.

## 11. Required inputs and outputs

Target signature only. The original dispatch_tool stays available unmodified at its call boundary.

```python
async def dispatch_tool_result(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, _ToolHandler],
    granted_permissions: frozenset[str],
) -> ToolCallResult
```

Tool name and decoded arguments are untrusted. Bindings and the per-call immutable grant snapshot come only from application code. Python binding errors such as missing required keywords remain TypeError before the body executes.

Define module-level typing aliases and TypedDict shapes. No optional or additional keys.

| Name | Exact shape |
|---|---|
| ToolErrorCode | Literal of the three code strings in section 13 |
| ToolError | code of ToolErrorCode and message of str |
| ToolSuccess | ok of Literal[True] and result of dict[str, Any] |
| ToolFailure | ok of Literal[False] and error of ToolError |
| ToolCallResult | ToolSuccess or ToolFailure as a Python 3.11 union |

Example success for a test handler returning an empty dictionary

```json
{"ok": true, "result": {}}
```

Example failure for an unauthorized create_task proposal

```json
{"ok": false, "error": {"code": "TOOL_UNAVAILABLE", "message": "Tool unavailable."}}
```

No tool ID, traceback, field list, retry hint, null placeholder, HTTP status, provider record or persisted data. Nested success values remain arbitrary Python data.

## 12. Dependencies and integration requirements

The project requires Python ≥3.11 and Pydantic ≥2,<3. The reviewed lock resolves Pydantic 2.14.4 and pydantic-core 2.50.5. Use standard typing, existing unittest and asyncio. No new configuration, dependency, lock, environment, network, database or service changes. Keep the new entry point disconnected from live tools.

Reference material for the rationale includes [Python 3.11 asyncio exceptions](https://docs.python.org/3.11/library/asyncio-exceptions.html), [Python 3.11 TypedDict](https://docs.python.org/3.11/library/typing.html#typing.TypedDict) and [OWASP error handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html). The names, shapes and messages here are Moonlight design decisions.

## 13. Error handling requirements

Use these exact pairs, including capitalization and punctuation.

| Code | Message |
|---|---|
| TOOL_UNAVAILABLE | Tool unavailable. |
| INVALID_ARGUMENTS | Invalid tool arguments. |
| TOOL_FAILED | Tool execution failed. |

Apply this ordered matrix. One narrow exception is needed to separate name errors from malformed grants in the shared first stage.

| Stage | Condition | Result |
|---|---|---|
| Python binding | Missing or positional trusted keyword | Let TypeError propagate. |
| Resolution and authorization | Non-plain tool name causing TypeError, registry KeyError or permission denial via PermissionError | TOOL_UNAVAILABLE |
| Resolution and authorization | TypeError for invalid grants with a plain tool name, malformed requirement RuntimeError or other ordinary exception | TOOL_FAILED |
| Argument validation | Non-plain dictionary causing TypeError or Pydantic ValidationError | INVALID_ARGUMENTS |
| Argument validation | Other ordinary exception, including an unexpected validator TypeError with a plain dict | TOOL_FAILED |
| Binding and execution | Any Exception from mapping access, missing or noncallable binding, handler call or await, including PermissionError, KeyError, TypeError and ValidationError | TOOL_FAILED |
| Return boundary | Handler returned anything except an exact built-in dict | TOOL_FAILED |
| Any stage | asyncio.CancelledError or another BaseException outside Exception | Propagate without wrapping. |

Within a stage catch the specific exceptions before an Exception fallback. To distinguish the two TypeError origins, inspect only the relevant built-in container type in that stage’s TypeError branch. Use type(tool_name) is str or type(arguments) is dict respectively. This is error classification after the original guard, with no second lookup or validation. Never inspect arguments on denial. Do not catch internal mistakes in result construction under a request error branch.

## 14. Security requirements

Keep rejection prior to argument or handler inspection. Never accept grants from untrusted keyword expansion. Every returned failure must be made of fixed literal values, independent of the exception, rejected data or tool identity. Never log, print, serialize or attach the caught exception. Do not expose raw errors through this API. Keep success data nested so a handler cannot override the outer ok flag. A handler’s data may itself contain private content. No client, provider or model should receive the complete success dictionary without a later approved output policy.

## 15. Testing instructions

**Coding agent writes test code only. Dan runs it.** Add exactly 14 new async unittest methods test_e01_… through test_e14_… to ToolDispatcherTests. Use subTest for variants. Keep the existing 27 dispatcher methods intact. Reuse the real registry, CREATE_GRANTS, a fresh VALID_PAYLOAD.copy(), RecordingHandler and WAIT_TIMEOUT. Use valid bindings and grants unless the case says otherwise.

For every returned failure assert exact whole-dictionary equality against literal expectations independent of production constants, ok is False, JSON round-trip equality and the specified invocation count. Confirm rejected inputs do not reach handlers. Use real exception instances. Do not serialize an exception to check redaction.

| ID | How to exercise | Expected behavior |
|---|---|---|
| E01 Success | Return an empty dict, then one containing ok=false, error and result keys from recording handlers. | Outer ok is True. Only ok and result present. Inner dictionary preserved by identity. One call with exact validated CreateTaskArgs per variant. |
| E02 Tool identity | Try a non-string, str subclass, empty string and unknown name with matching bindings where possible. | TOOL_UNAVAILABLE each time. Zero calls. |
| E03 Authorization order | Supply empty or unrelated grants with a valid payload, invalid dict and list. Use a test-local mapping that records and fails on get or indexing as in P07. Compare to E02’s literal expectation. | TOOL_UNAVAILABLE in every case. Zero reads or calls. |
| E04 Bad grants | With a known name supply None, a mutable set, a raw string and a frozenset mixing a valid grant with a blank member. | TOOL_FAILED even with invalid arguments. Zero calls. |
| E05 Argument container | With permission send None, list, string and dict subclass. | INVALID_ARGUMENTS. Zero calls. |
| E06 Model rules | Try empty dict, missing title, title of length 4 and 121, all-spaces title of length 5, invalid priority and forged granted_permissions. Also test titles of 5 and 120 valid characters. | Invalid variants return INVALID_ARGUMENTS, no calls. Both boundaries succeed once each. |
| E07 Binding faults | Use missing and noncallable bindings, then a mapping whose get raises KeyError. Repeat missing binding with invalid payload. | Valid payloads yield TOOL_FAILED. Invalid payload yields INVALID_ARGUMENTS first. No handler invocation. |
| E08 Handler exceptions | Use an async handler that records entry then raises KeyError, PermissionError, TypeError, RuntimeError or real ValidationError obtained as in D12. | Always TOOL_FAILED. Exactly one invocation per variant, no retry. Prior raw D12 still propagates identical exception objects. |
| E09 Invalid handler output | Return None, list, string and dict subclass from local async handlers. | TOOL_FAILED after one call each. No coercion. |
| E10 No disclosure | Put invented distinct sentinels in an unknown name, unrelated grant, invalid field value, extra key and handler exception. Include an Exception subclass whose str and repr raise AssertionError. Exercise all three codes. | Exact fixed responses, no sentinel in serialized errors. No formatting failure. Zero handler calls for rejection, one for execution failure. |
| E11 Fresh responses | Cause the same denial twice. After the first, mutate its inner message and add an outer key. | Second response intact. Both outer and inner objects are distinct. No calls. |
| E12 Cancellation | Follow D13. Start an authorized handler, signal entry with an Event, block, cancel the caller task and await it. Use bounded waits and cleanup in finally. | CancelledError reaches caller, no envelope. One invocation and no pending task. |
| E13 Concurrent isolation | Pause an allowed handler after entry. While paused, finish a denied call and a separate handler raising PermissionError. Then release the first. Use distinct recorders and bounded D14-style cleanup. | Respectively success, TOOL_UNAVAILABLE and TOOL_FAILED with invocation counts 1, 0 and 1. No shared output or grant state. |
| E14 Keyword boundary | Omit each trusted keyword separately, then supply each positionally while passing the other correctly. Await within assertRaises. | Python TypeError, no envelope and no calls. Do not assert interpreter wording. |

Inspect the first-stage configuration fallback against P10’s existing malformed metadata behavior and the unexpected validator fallback by source review. These two synthetic wrapper branches have no direct runtime claim without approved injection. Do not extend P10’s patch exception. Confirm by inspection that each stage runs at most once, with no payload copies, extra schema generation, retries or added I/O. Database consistency, network failures, authentication and production benchmarks have no execution path in this task.

**Handoff for Dan.** From the repository root in WSL with uv and the compatible locked environment, run the following commands individually and capture each immediate exit code.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expected on this baseline are 41 focused and 74 total passing with exit 0, no skips, errors or failures. The full total includes the focused run. Request counts, IDs, exit codes and sanitized failures. Include revision, reviewed file fingerprints and commands. Reconcile any discovery difference. Say **Awaiting Dan’s test results** and stop. Diagnose failures separately from environment issues. Any affected code change requires fresh evidence.

## 16. Expected results and gains

The future loop can distinguish an unavailable tool from correctable input and a failed execution. For example, invalid priority on an authorized call yields INVALID_ARGUMENTS without invocation. A downstream ValidationError after entry yields TOOL_FAILED after one invocation. This prevents the loop from treating a downstream failure as a request to resubmit data. The raw dispatcher remains available to internal callers requiring original exceptions.

## 17. Acceptance criteria

| Criterion | Required evidence |
|---|---|
| A. Stable, fresh, closed result shapes | E01, E09–E11, signature and type inspection |
| B. Authorization and input precedence preserved | E02–E07, E14, P01–P12 and inspection of shared helpers |
| C. No handler error mistaken for input rejection | E07–E08, D12 and review of stage-specific exception handling |
| D. Single invocation, cancellation and isolation preserved | E12–E13, D01–D15, P11–P12 and direct await review |
| E. Scope, evidence and gates respected | Reviewed diff, approval history, Dan’s focused and full results and explicit coverage limitations |

## 18. Completion checklist

- [ ] Dan approved the plan, then separately approved the latest understanding report before coding.
- [ ] Recheck tracked and untracked changes. Protect local edits and confirm only section 8 paths changed for this work.
- [ ] Inspect both APIs, exact error strings, rejection order, per-call isolation, original assertions and absence of live integration.
- [ ] Hand off commands and match Dan’s results to reviewed files. Record inspection-only cases separately.
- [ ] In task_completed_summary.md describe implementation, approach, behavior, created, modified and deleted files with purpose.
- [ ] Map A–E to manual and executed evidence separately. Include edge cases, security, regressions, deviations with reasons and approval, known bugs, limitations, unverified behavior and technical debt.
- [ ] Select exactly one status under AGENTS.md from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required evidence prevents completion. Never infer a pass from source inspection.
- [ ] Stop after the report. Wait for Dan. Do not start Task 07 or checklist closeout.

## 19. Known constraints and assumptions

The separate result API, exact dict requirement on its success path, shared response for unknown and denied tools and three fixed error codes are proposals for Dan’s approval. This task assumes trusted application wiring and current registry semantics. It does not grant authority, guarantee side-effect rollback, decide retry safety, sanitize successful data or make tools ready for production. Escalate any material checkout conflict before implementation.
