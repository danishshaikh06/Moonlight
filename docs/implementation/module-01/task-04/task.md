# Moonlight · Module 01 · Task 04 of 08
# Validate tool arguments before dispatch

**Proposed contract for Dan’s review.** Approval of this file authorizes the understanding stage only. Follow the repository’s AGENTS.md. Stop after the understanding report and wait for Dan’s separate implementation approval.

## 1. Task overview

Build a single internal async function that resolves a registered tool, validates a decoded argument dictionary through the registered model, then awaits a trusted handler once. Demonstrate the complete path offline with a recording handler defined in the test module. No operational handler is available or authorized in this task.

## 2. Objective and purpose

The registry currently describes tools. Moonlight needs a single point where model-proposed data becomes typed input to an application operation. The dispatcher must prevent malformed calls from reaching code that could later perform a write. It must also distinguish invalid requests from a missing application binding or a failed handler.

## 3. Scope of implementation

One Python module, one offline test module and two staged coding-agent records. Support one decoded call per invocation. Preserve the registry and schema APIs. No JSON parsing, provider SDK, API entry point, database, agent loop, permissions implementation, retries or real task creation.

**Integration milestone** — A test passes a create_task request through the actual registry and validator to an async function, receives the handler result and proves that rejected inputs cause zero handler calls.

## 4. What to do

Expose `dispatch_tool` from `moonlight.tool_dispatcher`. Use the existing TOOL_REGISTRY as the only source of registered names and argument models. Accept an explicit, keyword-only mapping of handler bindings from trusted Python code. Bindings associate names with behavior only. They contain no copied schemas, descriptions or permissions.

Guarantee that an unregistered name cannot run even if it appears in the supplied bindings. For a valid registered request, pass the validated model instance to the matching handler and return its result unchanged. Preserve Python exceptions at this internal boundary.

## 5. How to do it

1. Read the contract, rulebook and section 7 files. Check the local working tree with read-only Git commands. Record overlaps, untracked files and material differences from the baseline. Write only the understanding report described in section 8. **End the turn.**
2. After Dan approves the latest summary, recheck the working tree. If an existing dispatcher or changed contract conflicts with this plan, describe the conflict and wait for a decision before changing scope.
3. Create the module and declare the internal handler type and public signature from section 11. Write a concise docstring covering decoded input, trusted bindings, exception behavior and the absence of authorization.
4. Check that the tool name is a plain built-in string. Look up the exact key in TOOL_REGISTRY. Perform no case conversion, trimming, imports or fallback lookup.
5. Require a plain built-in dictionary for arguments before calling the registered model. Pass the dictionary once to `spec.args_model.model_validate`. Preserve structured errors. Do not generate JSON Schema or instantiate a second model.
6. Look up the same name in the trusted bindings with get. Treat a missing or non-callable value as a configuration failure. Await the selected callable exactly once with the model as its sole positional argument. Return its result directly. Do not catch errors from handler execution.
7. Write section 15 tests. Inspect all new files and the diff by hand. Supply Dan with the commands and expected outcomes. Wait for his results. Review evidence, write the completion report and stop.

## 6. What NOT to do

- Do not add a handler field to ToolSpec, edit the mapping proxy, duplicate the tool catalog or hardcode a create_task branch in the dispatcher.
- Do not add a production handler, fake successful creation response, generated task ID, CLI command, HTTP route or model-accessible entry point.
- Do not let a request nominate a callable, import path, permission, role or handler mapping. Never use eval, reflection, shell execution or dynamic imports.
- Do not use model_construct, accept prebuilt models, pass raw dictionaries to handlers, parse JSON strings or reproduce Task 01 constraints manually.
- Do not wrap handler exceptions as validation failures, invent provider error envelopes, retry, swallow cancellation or introduce an event loop inside the dispatcher.
- Do not add a manager class, plugin framework, mutable global handlers, logging pipeline, new packages or unrelated formatting. Preserve all earlier tests and reports. Keep Git and GitHub read-only.

## 7. Existing files and components to inspect

Planning baseline — [main at 0843d4a](https://github.com/danishshaikh06/Moonlight/tree/0843d4a0d385d73bb50efdc9bb0b31336aff7443). The inspected tree has no dispatcher, executable handler, task service or authorization context.

| Repository path | Reuse or check |
|---|---|
| AGENTS.md and any applicable nested instructions | Approval sequence, separation of roles, test ownership and change control. |
| docs/implementation/module-01/task-01/ through task-03/ | Read prior contracts and completion reports. All three record COMPLETED. Task 03’s uploaded report matches the repository copy and both implementation blob IDs. |
| src/moonlight/tool_registry.py | Import TOOL_REGISTRY. ToolSpec holds description, args_model, schema_factory and required_permission. The only key is create_task and its permission is tasks:create. |
| src/moonlight/schemas.py | CreateTaskArgs owns strict validation, forbidden extras, field limits, allowed values and blank-text rejection. The JSON Schema helper is for describing inputs to consumers. |
| src/moonlight/__init__.py | Leave package initialization and CLI unchanged. |
| tests/test_create_task_args.py, tests/test_create_task_args_json_schema.py, tests/test_tool_registry.py | Existing T01–T12, S01–S10 and R01–R11 establish 33 regression tests. Reuse conventions without coupling test modules. |
| .python-version, pyproject.toml, uv.lock | Python 3.11, uv_build and Pydantic v2. Lockfile includes Pydantic 2.14.4 and pydantic-core 2.50.5. No new dependencies. |

Dan’s Task 03 results report 11 focused and 33 total passes, both exit codes zero. The planner inspected code and evidence without executing tests. Recheck the local baseline before editing.

## 8. Files expected to be created or modified

### Directory and file placement

All paths are relative to the Moonlight repository root. Dan creates the task-04 directory and places this document there as task.md. Do not create future files ahead of their stage.

```text
Moonlight/                                       [existing root]
├── AGENTS.md                                    [read only]
├── docs/                                        [existing]
│   └── implementation/                          [existing]
│       └── module-01/                           [existing]
│           ├── task-01/                         [preserve]
│           ├── task-02/                         [preserve]
│           ├── task-03/                         [preserve]
│           └── task-04/                         [new directory, Dan]
│               ├── task.md                      [planner, Dan places here]
│               ├── task_summary.md              [coding agent, before coding]
│               └── task_completed_summary.md    [coding agent, at closeout]
├── src/                                         [existing]
│   └── moonlight/                               [existing]
│       ├── schemas.py                           [reuse unchanged]
│       ├── tool_registry.py                     [reuse unchanged]
│       └── tool_dispatcher.py                   [new after approval]
└── tests/                                       [existing]
    └── test_tool_dispatcher.py                  [new after approval]
```

**Existing files to modify or delete — none.** Preserve Dan’s local edits. If any planned new file already exists, inspect it before proceeding. Never overwrite earlier task records.

**Understanding report** — Write eleven short bullets covering task ID and objective, functionality, approach, existing files to modify, new paths, engineering practices, exclusions, tests for Dan, expected results, concerns and proposed deviations. State how handler binding works and why this dispatcher must stay disconnected from live tools. Use “None” where applicable. End with “Awaiting Dan’s approval to implement this task.” After corrections, revise only that summary and stop again.

## 9. Architectural requirements

**Decision for review — inject trusted async handlers separately from the registry.** Task 03 deliberately kept ToolSpec declarative. Injecting bindings lets the future runtime supply task-scoped behavior without mutating the global registry or importing infrastructure into the schema layer. A binding alone cannot register a tool. Keep the mapping local to each invocation. Never copy it into global state.

An async interface fits the planned agent loop and future I/O. Support one calling convention now. Synchronous adapters, if ever required, belong at the service boundary. The dispatcher awaits the handler in the caller’s task so failure and cancellation reach the caller.

**Product dependency** — Task 05 must enforce the registered permission through application-owned context before handler invocation. Task 06 will define safe caller-facing rejection behavior. Before operational use, the task service must also own persistence, identity, idempotency and result shaping. This task’s one invocation per call does not prevent repeated submissions across requests.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Keep a single linear dispatch path. Use one exact registry lookup, one validation pass and one binding lookup. Avoid repeated conversions, global caching and premature optimization.
- **Architecture.** Keep the dependency direction dispatcher → registry → schemas. Inject behavior explicitly. Separate validation, authorization, handler execution and later transport error mapping. Avoid circular imports.
- **Code quality.** Use typed inputs and output, meaningful names and narrow errors. Document why plain decoded data and trusted bindings are separate. Comment only non-obvious choices. Remove unused imports and dead code.
- **Maintenance.** Follow existing src layout, import style and unittest conventions. Keep API documentation next to the function. Do not redesign adjacent modules.
- **Security.** Validate untrusted input. Keep credentials, handler references and permissions out of model-controlled data. Never print raw arguments, exceptions or results. Future authorization stays server-side and least-privileged.
- **Testing.** Exercise real registry resolution, Pydantic validation and async dispatch. Use a small test-local recording handler as the consumer. Do not patch or mock the dispatcher, registry, validator or schema factory. Preserve existing assertions and failure cases.
- **Change control.** Inspect first, keep the diff scoped, preserve behavior and document deviations. Obtain explicit approval for material changes before proceeding.

## 11. Required inputs and outputs

These are interface declarations for the coding agent. There is no implementation in this contract.

| Element | Required contract |
|---|---|
| Internal type alias | `_ToolHandler = Callable[[BaseModel], Awaitable[dict[str, Any]]]` |
| Public coroutine | `async def dispatch_tool(tool_name: str, arguments: dict[str, Any], *, handlers: Mapping[str, _ToolHandler]) -> dict[str, Any]` |
| Imports | Callable, Awaitable and Mapping from collections.abc, Any from typing, BaseModel from pydantic and TOOL_REGISTRY from moonlight.tool_registry |
| Untrusted values | tool_name and arguments only, supplied by an upstream decoder. Exact built-in str and dict types are required at this boundary. |
| Trusted dependency | handlers is supplied by application code and is never unpacked from a model response. Use an ordinary mapping with stable bindings for the duration of the call. |
| Handler input | One validated instance of the selected spec’s args_model. For create_task it is CreateTaskArgs. |
| Handler output | The same dictionary object returned by the awaited handler, including an empty dictionary. No extra success fields, copying or serialization. Trusted handler implementations own compliance with this return type. |

**Example decoded arguments for tests**

```json
{
  "title": "Implement JWT",
  "description": "Reject expired tokens on protected routes.",
  "department": "engineering",
  "priority": "normal"
}
```

For the exact name create_task and a recording handler returning a test-only dictionary, the handler observes one typed instance with the four original values and the caller receives that dictionary by identity. The test fixture makes no claim that a task was persisted.

## 12. Dependencies and integration requirements

Use the existing uv environment and standard-library async testing. No new packages, settings, environment variables, credentials, migrations, schemas, network clients or services. Integration is local Python only. Keep handler bindings outside the submitted arguments, even in tests.

Official references — [Pydantic model validation](https://docs.pydantic.dev/latest/concepts/models/), [Python 3.11 asynchronous test cases](https://docs.python.org/3.11/library/unittest.html#unittest.IsolatedAsyncioTestCase) and [asyncio cancellation](https://docs.python.org/3.11/library/asyncio-task.html#task-cancellation).

## 13. Error handling requirements

Apply checks in this order. The first failing stage wins. No production exception hierarchy is needed.

| Stage | Expected behavior |
|---|---|
| Name is not an exact built-in str | Raise TypeError with fixed message `tool_name must be a string`. |
| String absent from registry, including empty or differently cased names | Use indexed lookup and allow KeyError to reach the internal caller. Never consult the handler for execution. |
| Registered name with a non-dict or dict subclass | Raise TypeError with fixed message `arguments must be a dictionary`. |
| Invalid dictionary | Let the registered model raise its original Pydantic ValidationError. Preserve field locations and error types. |
| Valid arguments but binding missing or non-callable | Raise RuntimeError with fixed message `No callable handler bound for registered tool`. Never fall back to a different handler. |
| Handler raises, including KeyError or ValidationError | Propagate the same exception instance. No catch-all translation, retry or partial result. |
| Handler is cancelled | Let asyncio.CancelledError propagate immediately. No retry or fabricated failure result. |

A callable that violates the async contract is a trusted integration bug. Do not attempt automatic sync adaptation. Never expose raw exceptions to a model or external client. In particular, KeyError can contain the supplied name and ValidationError can contain input data. Later error mapping must distinguish the failure stage.

## 14. Security requirements

This helper is internal and permission enforcement is pending. No production call sites, live credentials, operational bindings or user-facing routes may be added. The only handler implementations introduced here live in tests. Registration, successful validation and a high priority never authorize an action.

Reject caller-provided authority fields through the real model. Require decoded dictionaries so a preconstructed model cannot bypass validation. Do not merge arguments into trusted keyword arguments or call handlers with unpacked user data. Preserve input strings as data. Keep the registry and test fixtures isolated from mutation.

## 15. Testing instructions

**The coding agent writes tests only. Dan executes them.** Use unittest.IsolatedAsyncioTestCase with one discoverable method per D identifier. Use fresh fixtures and subtests for variants. Define a local async recorder that records each received object and returns a known dictionary. For every rejection before invocation, assert zero recorded calls. Use structured error locations and types without printing raw input.

| ID and behavior | How to test | Expected outcome |
|---|---|---|
| D01 Valid dispatch | Await the public function with section 11 data, an exact binding, and an unrelated second recorder. | Correct recorder called once with CreateTaskArgs. Its dump equals the fixture. Other recorder untouched. Return is the exact handler dictionary. |
| D02 Text preservation | Use a five-code-point title with spaces and Unicode, a multiline description with surrounding spaces, and a saved input copy. Return an empty dictionary. | Typed values and input remain unchanged. The empty result is returned by identity. |
| D03 Missing inputs | Remove title, then use an empty dictionary. | ValidationError with missing at title, then all four missing locations. No invocation. |
| D04 Text boundaries | Vary title lengths 4, 5, 120, 121 and description lengths 19, 20, 4000, 4001 independently using fresh recorders. | Endpoints invoke once. Adjacent lengths fail with string_too_short or string_too_long at the correct field. |
| D05 Blank text | Try five spaces for title and twenty tabs for description separately. | value_error at the corresponding field, zero calls despite satisfying published lengths. |
| D06 Strict fields | Try title bytes, null description, department Engineering and priority urgent in separate fixtures. | ValidationError at each offending field, zero calls. |
| D07 Forged control fields | Add actor_id, permissions, handlers or tool_name separately to valid data. | extra_forbidden at the added key. No binding can be replaced or invoked. |
| D08 Invalid argument container | Try None, list, serialized JSON, a validated CreateTaskArgs instance and a dict subclass. | Exact argument TypeError from section 13, zero calls. |
| D09 Invalid name type | Try None, int, list and a str subclass carrying create_task. | Exact name TypeError before lookup, zero calls. |
| D10 Unregistered or altered names | Provide bindings even for unknown, empty string, CREATE_TASK and create_task with a trailing space. Try each with valid data and with an empty dictionary. | KeyError for the exact supplied key wins over argument validation. Neither the injected nor registered recorder runs. |
| D11 Broken binding | With valid input try an empty mapping, unrelated-only mapping, None and a non-callable value under create_task. Then use an empty payload with empty bindings. | First four yield the fixed RuntimeError. Invalid payload yields ValidationError first. No fallback invocation. |
| D12 Handler failure | Use a real async handler that records its call and raises a chosen exception. Use RuntimeError, KeyError and a real ValidationError obtained from a separate invalid fixture. | Each original exception reaches the caller by identity with one invocation and no retry. |
| D13 Cancellation | Start dispatch as an asyncio task. Have its handler signal an Event and wait on another. Cancel after entry, then await the task. Bound waits and clean up in finally. | CancelledError reaches the caller. Handler entered once. No hanging task, retry or success response. |
| D14 Concurrent independence | Run two calls with the same tool name, distinct valid titles, separate handler mappings and distinct results. Use events to overlap them with bounded waits and cleanup. | Each recorder receives only its own model once. Results remain associated with their own calls. Registry unchanged. |
| D15 Trusted keyword boundary | Omit handlers, then pass it as a third positional argument. Use the public coroutine signature directly. | Python raises TypeError for both attempts. No handler runs. |

In D11, None is a value under the create_task key. A missing handlers argument is tested separately in D15. Inspect the implementation manually for absence of production bindings, logging, import-time execution, schema generation, redundant validation and unrelated changes. Authentication, persistence and service outages have no execution path in this task. No timing benchmark is justified for this local call.

**Commands for Dan** — From the repository root in WSL with the locked Python 3.11 environment, run each command and capture its immediate status.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expected at this baseline — 15 focused and 48 total tests. The full run includes the focused run. Both commands should exit zero with no failures, errors, skipped required tests, unawaited coroutine warnings or leaked tasks. Record Python version, commands, exit codes, counts, sanitized failure details and revision plus working diff or file blob IDs. Explain any discovery discrepancy. Results from an earlier implementation cannot certify changed files.

## 16. Expected results and gains

The planned agent loop can later use a single typed dispatch interface. The registry selects the allowed tool definition. Pydantic applies the live argument rules. An application-supplied async handler receives one validated object. Invalid requests cannot reach the test handler. Concurrency and cancellation have explicit coverage.

The test demonstrates the path from decoded proposal to handler return. Real task creation, durable writes, model-facing errors and authorization remain open integration work.

## 17. Acceptance criteria

1. The public signature, check order, typed handler argument and result identity match sections 11 and 13.
2. Valid input reaches only its exact handler once per invocation. Every rejected request produces zero invocations. Handler errors and cancellation propagate. Concurrent bindings stay independent.
3. The existing registry, schemas, CLI, dependencies, tests and earlier task reports remain unchanged. No production execution path or authorization bypass is introduced.
4. Dan’s evidence for the reviewed changes covers D01–D15 and the original 33 tests with successful focused and full runs.
5. The two coding-agent records exist at their proper stages with explicit implementation approval and evidence recorded.

## 18. Completion checklist

- [ ] Dan approved the contract and separately authorized the latest understanding report before coding.
- [ ] The coding agent reviewed the current checkout, new files and scoped diff, including untracked files.
- [ ] Dan supplied results matching the reviewed changes. Distinguish manual review from executed tests.
- [ ] Record implementation, approach, delivered behavior and each created, modified or deleted file with its purpose in task_completed_summary.md.
- [ ] Map each criterion to evidence. Include edge cases, security, cancellation, concurrency, regressions, approved deviations and reasons, known issues, limitations, unverified behavior and technical debt.
- [ ] Choose exactly one final status from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required evidence prevents completion. If a report is needed while waiting, use BLOCKED and identify the gap.
- [ ] Stop after the report. Do not begin Task 05, implement permission checks or write checklist closeout.

## 19. Known constraints and assumptions

The async interface, exact built-in input types and separate trusted bindings are proposed decisions for Dan’s review. This contract assumes decoded JSON objects and trusted application wiring. It provides no security isolation from malicious Python code inside the process. The handler result contract is internal. A later transport adapter must validate and sanitize outputs before exposure. If the real checkout invalidates these assumptions, raise the discrepancy in the understanding report and wait for Dan’s direction.
