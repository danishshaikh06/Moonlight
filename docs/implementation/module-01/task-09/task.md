# Moonlight · Module 01 · Task 09 of 09
# Integrate one model decision with authorized tool execution

**Contract for Dan’s review · Locked checklist revision 1.** Dan requested Task 09 planning. Contract approval permits only the understanding report. Follow AGENTS.md. Stop after that report and wait for Dan’s separate implementation approval.

## 1. Task overview

Connect the existing request builder, registry, dispatcher and serializer in one offline turn. A deterministic async fixture receives the actual scoped request and returns one untrusted JSON decision. The application executes at most one handler and returns one safe JSON string. No second model call.

Planning baseline is [main at 7c16bda](https://github.com/danishshaikh06/Moonlight/tree/7c16bda59f6555f7ba12a9f40e64056ece6a9e83). I inspected the locked checklist, completion records, prior contracts, source interfaces, tests and dependency files on GitHub. Dan accepted Task 08 and its report records 100 passing tests. These are historical results. The local working tree and new test results remain unverified.

## 2. Objective and purpose

The current tests exercise request construction and dispatch but no existing reviewed path takes a returned model decision through both. Close that gap. Demonstrate that a worker can propose create_task without controlling permissions, bypassing validation, leaking a handler payload or repeating an operation after failure. Module 02 can reuse this bounded operation inside a separately approved loop.

## 3. Scope of implementation

One public async function, private JSON decoding helpers, minimal reuse of existing dispatcher symbols and offline integration tests. Support exactly one tool-call decision in Moonlight’s internal fixture format. There is no free-text answer branch, batch, streaming protocol, external provider, API key, network, database, live handler, grant issuer, persistent memory, planning loop or retry. No implementation of another module.

## 4. What to do

- Use build_model_request once. A budget failure must stop the turn before the fixture runs.
- Capture the advertised tool names before handing over the mutable request. Await the fixture exactly once with the request and nothing else.
- Decode a single bounded JSON document. Reject malformed, ambiguous and forged envelopes without calling a handler.
- Permit execution only when the requested name was advertised and dispatch_tool_result independently authorizes it against a fresh application snapshot.
- Pass every returned outcome through serialize_tool_result exactly once. Preserve cancellation. Never send internal success data back to the fixture.

## 5. How to do it

**Before implementation approval** read the current contract, AGENTS.md and applicable nested instructions. Inspect git status --short, git diff, git diff --cached and untracked files. Search for competing turn helpers, callers and imports of the private names below. Read section 7. Write only the understanding report and stop.

**After separate approval** recheck the checkout and implement in order.

1. In tool_dispatcher.py rename the existing private _ToolHandler alias to ToolHandler and _failure factory to tool_failure. Update their internal references without changing signatures, messages, dictionary construction or behavior. Document tool_failure as a package-level factory for trusted ToolErrorCode constants. Never pass model text as a code. Keep _ERROR_MESSAGES private. Do not add wrappers, aliases or a second error table. If another consumer depends on either private name, report the conflict first.
2. In tool_turn.py define the signature and named response limit from section 11. Use the existing types and functions. Keep decoding private to this module. Implement a small JSON object-pairs hook that rejects repeated keys at any depth before constructing a dict. Reject non-standard numeric constants with parse_constant. Reject floating-point overflow with a finite-number check in parse_float. Leave ordinary integer decoding to Python.
3. At entry require callable get_grants and respond. Read get_grants() once and pass its result to build_model_request with the context, counter and limits unchanged. Rely on that function for validation, filtering and budgeting. Capture a local frozenset of the exact tool names in the finished request before the first await.
4. Await respond(request) once. Keep this await outside the decoder’s exception boundary. The fixture receives only ModelRequest. No handlers, executable callbacks, context object, grants or internal IDs. Never consult the mutable request again to authorize a returned name.
5. Decode the response with json.loads and the above hooks. Reject wrong input type, oversize text, syntax errors, duplicates and invalid envelope structure as defined below. Return the two decoded fields to the caller on success. Never extract fragments or decode a string inside arguments a second time.
6. If the parsed name is absent from the captured set, build TOOL_UNAVAILABLE via tool_failure. Otherwise read get_grants() again immediately before dispatch. Pass this new snapshot, the original trusted handlers and the decoded name and argument dictionary to dispatch_tool_result. Await once. No intervening model call, independent handler lookup, separate schema validation or permission implementation.
7. Feed either a locally constructed fixed rejection or the dispatcher outcome into the existing serializer and return its string. Do not parse or re-encode its return. Do not invoke dispatch_tool as well. A failure after handler entry never triggers another attempt.
8. Document the one-turn limit, callback trust, offline format and failure boundaries. Add section 15 tests. Inspect all changes and provide Dan the test handoff. Stop for evidence.

## 6. What NOT to do

- Never trust a model-supplied role, identity, grant, callable, permission, handler name outside the approved tool name field, or replacement registry. Never unpack the response into application keyword arguments.
- Do not authorize from the original grants alone, the mutated request, a tool’s visibility alone or a newly granted permission for a tool absent from the original request.
- No eval, Python literal parsing, Markdown extraction, permissive repair, coercion, last-key-wins decoding or silent selection of the first item from a list.
- Never catch the entire turn, catch BaseException, log raw decisions, format caught exceptions, expose payloads, add retries or assume a failed tool rolled back.
- No provider SDK, framework, new dependency, CLI change, database, secret, CI, test execution, Git write, branch, commit, push or unrelated cleanup. Do not weaken existing assertions.

## 7. Existing files and components to inspect

| Repository path | Purpose |
|---|---|
| AGENTS.md and applicable directory instructions | Authority, testing, reporting and scope |
| docs/implementation/module-01/checklist.md and checklist_completion_summary.md in the same directory | Locked revision 1, prior outcomes and completion demonstration |
| docs/implementation/module-01/task-01/ through task-08/ | Review contracts and completion reports, particularly Tasks 05–08 |
| src/moonlight/model_request.py | AgentContext, ModelRequest, build_model_request and counter contract |
| src/moonlight/tool_registry.py and schemas.py in the same directory | create_task, tasks:create, exact grants, CreateTaskArgs and schema factory |
| src/moonlight/tool_dispatcher.py | _ToolHandler, _failure, ToolErrorCode, dispatch_tool_result and serialize_tool_result |
| tests/test_model_request.py and tests/test_tool_dispatcher.py | M13 revocation, D12 failure identity, E08/E12 classification and cancellation, J10–J12 disclosure |
| pyproject.toml, uv.lock and src/moonlight/__init__.py | Python, dependency and CLI boundaries |

Preserve Dan’s local changes. If the checkout differs materially, identify what is unknown and ask for the smallest necessary clarification before changing scope.

## 8. Files expected to be created or modified

Paths are relative to the Moonlight root. Only task-09/ is a new directory. No deletions. All unlisted files remain read-only.

| Directory | File | Owner and action |
|---|---|---|
| docs/implementation/module-01/task-09/ | task.md | Dan creates the directory and places the approved contract here. Coding agent reads only. |
| docs/implementation/module-01/task-09/ | task_summary.md | Coding agent creates before code edits and stops. |
| src/moonlight/ | tool_dispatcher.py | Coding agent modifies only the two symbol names, references and factory documentation after approval. |
| src/moonlight/ | tool_turn.py | Coding agent creates the one-turn integration after approval. |
| tests/ | test_tool_turn.py | Coding agent creates the offline integration tests after approval. |
| docs/implementation/module-01/task-09/ | task_completed_summary.md | Coding agent creates after evidence review or for a documented blocker. |
| docs/implementation/module-01/ | checklist.md | Coding agent updates only after the report and Dan’s separate documentation approval. |
| docs/implementation/module-01/ | checklist_completion_summary.md | Same approval gate. Preserve prior entries and leave final module closeout to the planner. |

The short understanding report must contain eleven labeled items covering objective, observable behavior, approach, existing files to modify, new files, practices, exclusions, tests and commands for Dan, expected results, concerns and proposed deviations. Explain why both the original advertised set and fresh authority matter. Identify the two new package-level names and why they are needed. End with **Awaiting Dan’s approval to implement this task.** End the turn. After corrections revise only this summary and stop again.

## 9. Architectural requirements

**Decision for Dan.** Use an injected async response function and synchronous grant reader. The former lets an offline fixture inspect the exact request. The latter lets the application withdraw permission during the await. Each callback is bound by trusted wiring to one application context. No agent permission dictionary or role-policy service belongs here.

The permitted execution set is the intersection of the tools advertised at request time and those authorized at dispatch time. Capture names rather than copying the whole request. The dispatcher owns the second check. A fresh grant reader is required even for tests using a constant frozen set. No task-wide cached decision.

Use the existing error vocabulary. A malformed model decision maps to INVALID_ARGUMENTS. A well-formed decision naming a hidden or unknown tool maps to TOOL_UNAVAILABLE. This proposal keeps the four existing wire outcomes and deliberately does not distinguish malformed protocol from schema rejection externally.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** One public operation with small private decoder helpers. No adapter class, plugin system, generic workflow engine or duplicate validator.
- **Architecture.** Dependencies point from tool_turn to model_request and tool_dispatcher. No reverse imports. Keep model data separate from authority and handler wiring.
- **Quality.** Use Python 3.11-compatible types, meaningful names, named limits and narrow error boundaries. Explain non-obvious ordering. Remove unused code introduced by the task.
- **Maintainability.** Match project style. Preserve existing APIs, prior tests and unrelated files. Document fixture assumptions and limitations at the public boundary.
- **Security.** Treat decisions as untrusted data. Keep credentials and private fields out of requests, diagnostics and reports. Enforce exact names and least privilege.
- **Testing.** Exercise real request construction, authorization, schema validation, dispatch and serialization. Use deterministic test callbacks. No new mocks or patches. Preserve earlier assertions.
- **Change management.** Inspect tracked and untracked changes. Protect local edits. Explain deviations, their impact and approval before making material changes.

## 11. Required inputs and outputs

Target signature only

```python
async def run_tool_turn(
    context: AgentContext,
    *,
    get_grants: Callable[[], frozenset[str]],
    handlers: Mapping[str, ToolHandler],
    context_window_tokens: int,
    reserved_output_tokens: int,
    count_tokens: Callable[[ModelRequest], int],
    respond: Callable[[ModelRequest], Awaitable[str]],
) -> str
```

The trusted reader supplies current effective grants for this context. The counter is synchronous and read-only under Task 08. A test-only async responder receives the built request and supplies exactly one plain string. Use this provider-independent fixture shape.

```json
{"name":"create_task","arguments":{"title":"Review change","description":"Review the proposed change for correctness.","department":"quality","priority":"normal"}}
```

Require a single JSON object with exactly name and arguments. Name must be a nonblank string, used verbatim without trimming or case conversion. Arguments must be a JSON object. Its inner fields are validated only by the existing dispatcher. An empty argument object is structurally valid but fails the current create_task schema when authorized. Accept ordinary JSON whitespace around the document. Reject trailing content, extra keys, batches, double-encoded arguments and repeated object keys, including escaped equivalents.

Proposed MAX_DECISION_CHARS = 65_536 Python string characters, inclusive. Check exact str type and length before decoding. This offline cap leaves room for the existing text fields and escaping. It is independent of the request token budget and is not a provider output-token guarantee.

Return exactly one of these existing strings, with no surrounding whitespace or extra JSON encoding.

```jsonl
{"ok":true}
{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}
{"ok":false,"error":{"code":"INVALID_ARGUMENTS","message":"Invalid tool arguments."}}
{"ok":false,"error":{"code":"TOOL_FAILED","message":"Tool execution failed."}}
```

## 12. Dependencies and integration requirements

Reviewed Python ≥3.11 with uv and Pydantic 2.14.4 locked under the existing 2.x constraint. Use only the standard library and existing Moonlight modules. No dependency, environment, package export, database schema, migration or configuration changes. No real provider, token counter or task service is required.

See [Python 3.11 JSON decoder hooks](https://docs.python.org/3.11/library/json.html#json.loads) and [asyncio cancellation](https://docs.python.org/3.11/library/asyncio-exceptions.html). The decision format, character limit and error mapping are Moonlight proposals for this contract.

## 13. Error handling requirements

| Stage | Required outcome |
|---|---|
| Binding and trusted callbacks | Preserve Python binding TypeError. Check get_grants then respond for callability before work. Raise TypeError with “Invalid grant reader” or “Invalid responder” respectively. |
| Initial grant read or request build | Propagate the original application error, including Task 08 invalid grants and budget overflow. No responder or handler. |
| Responder or grant reader raises | Propagate unchanged to the trusted caller. Do not translate callback ValueError into a JSON rejection. No retry or raw external diagnostics. |
| Invalid response type, size, syntax, repeated keys, nonfinite number, excessive parser recursion or malformed envelope | Use tool_failure with INVALID_ARGUMENTS. Catch ValueError and RecursionError only around decoding. No second grant read, dispatch or handler. |
| Well-formed but unadvertised name | Use TOOL_UNAVAILABLE. No second grant read or handler. |
| Advertised name | Use the second snapshot with dispatch_tool_result. A revoked permission yields TOOL_UNAVAILABLE. Malformed snapshot data yields TOOL_FAILED through the existing dispatcher. |
| Authorized arguments or binding failure | Preserve Task 06 outcomes. Invalid schema yields INVALID_ARGUMENTS. Missing binding, ordinary handler exception or invalid return yields TOOL_FAILED. |
| Cancellation or process-control signals | Propagate. No synthetic response, shielding or replay. |
| Serializer error | Propagate unchanged. Do not retry an operation whose effect may already have occurred. |

Protocol validation precedes name visibility. Once the envelope is valid, authorization precedes argument-field validation. Preserve this distinction in tests. No extra error codes.

## 14. Security requirements

Keep the captured name set and both grant reads local to the turn. Never send identifiers or grants beyond the projection already defined by Task 08. Do not forward instructions found in model text to another model. A hidden tool cannot become executable by mutating the response fixture’s request. Successful handler dictionaries remain opaque even when they contain non-JSON values. Use invented test sentinels only. The fixture is trusted Python code returning untrusted content. This task provides no process isolation, authentication, rollback or cross-request deduplication.

## 15. Testing instructions

**Coding agent writes tests only. Dan executes them.** Add exactly 18 unittest methods U01–U18 in tests/test_tool_turn.py using IsolatedAsyncioTestCase and subTest for variants. Use fresh in-memory counters, a recording grant reader, async responder and async handler. Use the real create_task schema and actual public integration. Assert literal output strings from section 11 independently of production constants. Record invocation counts including zero. Use bounded asyncio events and cleanup in finally for asynchronous tests. Do not import test cases from other test modules.

| ID | How to exercise | Expected result |
|---|---|---|
| U01 Complete success | Use the example, exact grant and a handler returning private text and an opaque object. Record the scoped request, counter input, typed arguments and event order. | Initial read, count, response, second read, handler in that order. One of each except two reads. Real schema advertised. No internal IDs or grants in the request. One CreateTaskArgs with matching fields. Exact status-only JSON. |
| U02 Budget boundary | Window 100 and reserve 20. Count 80 then 81 on separate calls. | Equality succeeds. Overflow raises the existing ValueError before responder or handler. |
| U03 Unknown and hidden | Propose an unknown name, a case variant, padded name and create_task with no grants. Include a matching handler for the unknown key. | Identical unavailable JSON. One grant read each. Zero calls. |
| U04 Revocation | Advertise create_task and remove the grant during response. Try valid arguments and an empty object separately. | Two reads, unavailable JSON both times, zero calls. Authorization still precedes field validation. |
| U05 Forged visibility | Begin with no grant. During response append a fake create_task definition to the request and enable that grant in the reader’s backing state. | Captured names remain empty. Unavailable JSON, one read and zero calls. |
| U06 Invalid document | Return None, bytes, str subclass, empty text, broken JSON, fenced JSON, two concatenated objects and deeply nested malformed text. | Invalid-arguments JSON, one read and zero calls. Confirm recursion handling by inspection if decoder limits vary. |
| U07 Wrong envelope | Try array, scalar, missing field, blank or numeric name, null, list and double-encoded arguments, and top-level handlers or granted_permissions. | Invalid-arguments JSON. No second read or call. |
| U08 Ambiguous JSON | Use raw strings with duplicate name, duplicate inner priority, escaped equivalent keys and nonfinite values NaN, Infinity, -Infinity and 1e999 inside arguments. | All fail during decoding with invalid-arguments JSON. One read, zero calls. |
| U09 Size | Pad a valid document using trailing JSON spaces to exactly 65,536 characters and one more. | At the limit succeeds once. Over limit rejected before dispatch. |
| U10 Real validation | Authorized create_task with missing title, blank title, invalid priority and a forged permissions field inside arguments. | Two reads and invalid-arguments JSON. Handler never entered. |
| U11 Binding and result faults | Supply no binding, a noncallable and an async handler returning a list. | Failed JSON. First two never invoke a handler. Third invokes once. |
| U12 Handler failure | Raise PermissionError, KeyError and ValueError with private sentinels after recording entry. | Failed JSON, one invocation per variant, no disclosure or replay. |
| U13 Reader failure | Raise a sentinel exception on first or second read. Separately return malformed grants on first or second read. | Raised exception identity preserved. Bad initial snapshot raises existing TypeError before response. Bad second snapshot yields failed JSON. No handler. |
| U14 Response failure | Raise a specific ValueError inside the async fixture. | Same exception propagates, one read, one response attempt and zero handler entries. |
| U15 Cancellation | Pause inside responder, then in a separate case inside handler. Cancel the turn after entry and await it. | CancelledError propagates. Zero and one handler entries respectively. No leaked tasks. |
| U16 Concurrent turns | Pause an authorized turn in its responder. Complete a separate denied turn for the same tool, then resume the first. | Denial and success remain isolated. Distinct roles and facts. Only the authorized handler runs once. |
| U17 Call boundary | Omit each trusted keyword separately, pass a positional callback, then supply noncallable reader or responder. | Binding or specified TypeError before reads, counting, response or handling. |
| U18 Counter failure | Make the counter raise a sentinel exception after observing the full request with schema. | Same exception instance, one read and count, no model or handler invocation. |

Inspect decoder scope, absence of duplicate dispatch and serializer failure propagation manually. Existing J tests cover serialization. No database, external authentication or network path is present. Response-size boundaries and call counts cover bounded work. No performance benchmark claims.

**Commands for Dan** — From the Moonlight repository root in WSL with uv and the locked environment, capture each immediate exit code.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_turn.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expected on the reviewed baseline are 18 focused and 118 total passing, exit 0, no failures, errors or skips. Full includes focused. Give Dan the working directory, commands, expected IDs, reviewed revision and fingerprints. Request actual counts, IDs, warnings, exits and sanitized failures. Say **Awaiting Dan’s test results** and stop. Investigate discovery drift and separate environment failures from code defects. Require fresh evidence after affected changes.

## 16. Expected results and gains

Dan can demonstrate the whole Module 01 path offline. A scoped request advertises a permitted tool, one simulated decision reaches a typed handler once and only a safe acknowledgment returns. Hidden tools, revoked grants, malformed decisions and over-budget requests stop at observable boundaries. This demonstrates controlled execution with test handlers. It does not demonstrate live model reliability or persistent task creation.

## 17. Acceptance criteria

| Criterion | Evidence required |
|---|---|
| A. Request reaches one fixture only after budgeting | U01–U02, U14, U17–U18 and event sequence |
| B. Visibility and current authority both required | U03–U05, U10, U13, U16 and source inspection |
| C. Exactly one bounded, unambiguous decision | U06–U09 and inspection of decoder hooks |
| D. Existing output policy, cancellation and invocation count preserved | U01, U10–U12, U15–U16 and J/D/E regressions |
| E. Integrated module demonstration and scope | Dan’s focused and full evidence, unchanged prior assertions, reviewed file identities and explicit approvals |

## 18. Completion checklist

- [ ] Dan approved this contract and separately approved the latest task_summary.md before code changes.
- [ ] Review tracked and untracked changes against section 8. Verify criteria A–E. Distinguish manual findings from Dan’s executed evidence.
- [ ] First create docs/implementation/module-01/task-09/task_completed_summary.md. Include implementation, behavior, files and purposes, approval record, test commands, revision, fingerprints, counts, exits, edge cases, security, regression evidence, approved deviations, unresolved issues, limitations, unverified behavior and technical debt.
- [ ] Use exactly one supported status from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required evidence prevents completion.
- [ ] After creating the report, request Dan’s explicit permission to update both docs/implementation/module-01/checklist.md and docs/implementation/module-01/checklist_completion_summary.md. Stop and wait before either edit. Documentation approval does not establish Task 09 acceptance.
- [ ] Only once authorized, check both records for missing earlier tasks. For each gap inspect Section 18 of the corresponding docs/implementation/module-01/task-01/task.md through task-08/task.md and cross-reference its sibling task_completed_summary.md with actual approvals and acceptance decisions.
- [ ] Identify missing or inconsistent evidence and ask Dan before recording affected outcomes. Preserve all historical decisions. Never infer acceptance from a report or mark unverified work complete.
- [ ] When authorized, update both records accurately with task outcomes, status and approval history. Distinguish reported completion, independent review and Dan’s acceptance. Do not overwrite prior entries or change locked scope.
- [ ] Stop. The planner prepares final module closeout only after all nine tasks have been reviewed and accepted. Dan separately approves progression. Do not begin Module 02.

## 19. Known constraints and assumptions

Dan is reviewing the fixture protocol, two synchronous grant reads, original advertised-name snapshot, error mapping, 65,536-character cap and two symbol promotions. Recheck these against the actual checkout. Report unexpected dependencies before implementation. This turn accepts only a tool decision. A future live adapter must define provider parsing, token accounting, response limits and non-tool replies. No such work is authorized here.
