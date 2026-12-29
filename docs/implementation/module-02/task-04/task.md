# Moonlight · Module 02 · Task 04 — Agent Decision Schema

**PROPOSED · Awaiting Dan’s contract approval**

## 1. Task overview

Agent Fundamentals · Locked revision 1 · Task 04 of 12 · 29 December 2026  
Reviewed GitHub [main at d08e29c](https://github.com/danishshaikh06/Moonlight/tree/d08e29c05aa913b17534014953e7f57d996da968). This is the remote baseline. Verify local HEAD and uncommitted work separately.

Dependencies are Module 01 Task 09’s JSON tool decision and Module 02 Task 03’s bound execution context. Dan explicitly accepted Task 03 when requesting Task 04. Tasks 01–03 are accepted. The previous report records 160 passing tests. New evidence is still required.

**After Dan approves this document, write only the understanding report and stop.** This contract assigns one task. Its approval does not authorize code edits.

## 2. Objective and purpose

Moonlight currently expects every model reply to propose one tool. An answer or a request for missing information would be treated as malformed tool input. Give the future agent loop one typed way to distinguish three proposals before it chooses any action. An invalid reply must never be mistaken for a legitimate blocker or successful completion.

## 3. Scope of implementation

Deliver a strict, bounded JSON parser, three discriminated Pydantic models, a generated validation schema and offline tests. Share the existing JSON decoding rules with the legacy turn. Preserve its separate two-field protocol, public output and authorization order. Only the four source/test paths in Section 8 are authorized after implementation approval. No deletions.

Task 04 ends at validated data. Task 10 will consume the typed decision and coordinate execution. Task 11 owns terminal outcomes. No change to either assignment or the locked list.

## 4. What to do

- Accept exactly one tagged JSON object and return exactly one of ToolDecision, FinalDecision or BlockedDecision.
- Reject missing, unknown, conflicting and extra fields without guessing intent. Expose one fixed parser error.
- Provide a fresh machine-readable schema derived from those same types.
- Keep both protocol boundaries explicit. A legacy tool reply remains valid only at the legacy turn. A tagged proposal must never execute through that turn automatically.
- Demonstrate compatibility through the real Task 03 context, including the absence of dispatch on invalid input.

## 5. How to do it

1. Inspect Section 7, applicable rules, local HEAD, tracked, staged and untracked changes. Compare to Section 1. Identify competing definitions, pending edits and any incompatible instructions before changing files.
2. Create task_summary.md with eleven short numbered points covering objective, functionality, approach, existing files to modify, new files, engineering practices, exclusions, tests and commands for Dan, expected outcomes, concerns or ambiguities, and proposed deviations. Use “None” where applicable. End with **Awaiting Dan’s approval to implement this task.** Stop. If corrected, revise only the summary and wait again. No scaffolding, installs, formatting or test execution.
3. After explicit implementation approval, recheck local changes. Extract the transport-level portion of tool_turn._decode_decision into decision_json.py. Move MAX_DECISION_CHARS and the current duplicate-key, constant and finite-float helpers there. Provide decode_decision_object(response: str) -> dict[str, Any]. Preserve the exact str check, inclusive cap, one json.loads call with all three hooks and exact dict root check. Leave field selection to each consumer.
4. In tool_turn.py import the shared decoder and retain access to MAX_DECISION_CHARS under the original module name. Keep _decode_decision as the legacy envelope check returning the existing tuple. Preserve exact keys, nonblank name, dict arguments, existing error mapping and callback order. Remove only imports and helpers made redundant by extraction. Do not change run_tool_turn behavior.
5. In agent_decision.py define the three strict models in Section 11. Use required Literal tags and a type alias AgentDecision built with Annotated and Field(discriminator="kind"). Use ConfigDict(strict=True, extra="forbid") on each model. Share nonblank validation for name, answer and reason using one reusable annotated string type or equivalent small validator. Require at least one character and separately reject whitespace-only text without stripping valid content.
6. Build one private module-level TypeAdapter for AgentDecision. parse_agent_decision calls the shared decoder once and validates the decoded object once with the adapter’s validate_python in strict mode. Use Section 13’s fixed failure contract. No reparsing, tag injection or alternate format.
7. Implement agent_decision_json_schema() using the same adapter’s json_schema in validation mode. Return a fresh structure each call. Document the runtime checks JSON Schema cannot fully express here, especially duplicate keys, document size and nonblank text.
8. Write the tests specified below. Manually inspect the complete diff and new files. Hand off commands and file identities to Dan. Stop for results, then follow Section 18.

## 6. What NOT to do

- No untagged fallback in the new parser, automatic detection, default kind, tag aliases, coercion, markdown fence removal, partial JSON recovery, retries or concatenated decisions.
- Do not use a second JSON decoder, model_validate_json or validate_json on raw input. Duplicate keys must be caught before a dictionary loses them.
- Never treat a valid tool envelope as authorization, run a handler, fetch permissions, consult the tool registry or validate a specific tool’s arguments inside the parser. Do not add a tool name enum that freezes today’s registry.
- No reasoning transcript, hidden scratchpad, plan, memory, run status, approval flag, new prompt, loop, routing, provider integration, API, persistence, framework, CLI or package export.
- Do not modify existing tests, execution context, registry, policy, dispatch, request builder, dependency files or prior reports. No branch, staging, commit, push, PR, deployment or external action. Do not read planner-only instructions.

## 7. Existing files and components to inspect

Paths start at the existing Moonlight checkout. Inspect the following before the understanding report.

| Read first | Purpose |
|---|---|
| AGENTS.md and all applicable nested AGENTS.md along affected paths | Authority, working-tree protections and testing rules |
| docs/implementation/module-02/checklist.md and docs/implementation/module-02/checklist_completion_summary.md | Locked revision, scope and historical decisions |
| docs/implementation/module-02/task-04/task.md | This assignment |
| docs/implementation/module-01/task-09/task.md and docs/implementation/module-01/task-09/task_completed_summary.md | Existing transport limits, authorization and wire outcomes |
| docs/implementation/module-02/task-03/task.md and docs/implementation/module-02/task-03/task_completed_summary.md | Bound run, callback sequence and historical baseline |
| src/moonlight/tool_turn.py | MAX_DECISION_CHARS, _unique_object, _reject_constant, _finite_float, _decode_decision and run_tool_turn |
| src/moonlight/execution_context.py and src/moonlight/model_request.py | AgentExecutionContext.run_turn and scoped ModelRequest |
| src/moonlight/schemas.py | CreateTaskArgs and create_task_args_json_schema conventions |
| src/moonlight/tool_registry.py and src/moonlight/tool_dispatcher.py | Registry lookup, validation after authorization and public serialization |
| src/moonlight/agent_permissions.py and src/moonlight/agent_registry.py | Registered identity and permission ceilings for fixtures |
| tests/test_tool_turn.py and tests/test_execution_context.py | U01–U18 and X01–X16, especially invalid inputs, exact results and recorded events |
| pyproject.toml and uv.lock | Python and locked Pydantic compatibility |

## 8. Files expected to be created or modified

Root is the existing Moonlight repository, last reported at /home/danish/projects/Multi-Agent-System/moonlight in WSL. Verify locally. Reuse docs/implementation/module-02/, src/moonlight/ and tests/. Dan creates docs/implementation/module-02/task-04/ if absent. Preserve existing work.

| Repository-relative path | Owner, action and timing |
|---|---|
| docs/implementation/module-02/task-04/task.md | Planner supplies. Dan places. Coding agent reads only. |
| docs/implementation/module-02/task-04/task_summary.md | Coding agent creates after contract approval. Stop for separate approval. |
| src/moonlight/decision_json.py | Coding agent creates after implementation approval. Shared bounded JSON decoding only. |
| src/moonlight/tool_turn.py | Coding agent modifies after implementation approval solely for decoder extraction and compatibility. |
| src/moonlight/agent_decision.py | Coding agent creates after implementation approval. Models, adapter, parser and schema. |
| tests/test_agent_decision.py | Coding agent creates after implementation approval. V01–V18 only. |
| docs/implementation/module-02/task-04/task_completed_summary.md | Coding agent creates after reviewing Dan’s evidence or identifying a concrete blocker. Then request documentation approval and stop. |
| docs/implementation/module-02/checklist.md | Coding agent updates verified history only after the report and Dan’s explicit approval for both records. |
| docs/implementation/module-02/checklist_completion_summary.md | Same approval gate. Coding agent updates progress only. Planner owns final module closeout. |

No other modifications, directories, placeholders, renames or deletions.

## 9. Architectural requirements

**Decision proposed for contract approval.** Keep the new tagged schema separate from the tool-only turn. The existing turn has a status-only result and no place to return an answer or blocker. Extending it now would blur validation and execution and change existing callers. Both consumers instead import a small standard-library decoder, which imports neither consumer. This adds one small module while preventing drift in hostile-input handling.

Use an explicit kind discriminator instead of trying variants in sequence. A strict tagged union gives one source for typed output and generated schema. A hand-maintained schema would duplicate field definitions. Construct the adapter once, never cache responses or mutable schema results.

The future loop must route the typed result from a single model response. A tool proposal must still pass the original advertised-name check, fresh permission lookup, dispatcher and argument schema. Do not add a second model call or replay a received response to force it through the current turn. That integration remains outside this contract.

References for the pinned environment include [Pydantic discriminated unions](https://docs.pydantic.dev/latest/concepts/unions/#discriminated-unions), [TypeAdapter](https://docs.pydantic.dev/latest/concepts/type_adapter/) and [Python 3.11 JSON hooks](https://docs.python.org/3.11/library/json.html#json.loads). Pause for Dan if the actual checkout requires a different API or material design change.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity** — Keep transport decoding, variant validation and execution separate. Use small focused functions. Avoid generic parser frameworks or duplicate logic.
- **Architecture** — Keep imports one-way and explicit. Follow existing schema and turn conventions, preserve established interfaces and avoid circular dependencies.
- **Quality** — Use descriptive names, typed signatures and a named size limit. Keep Any confined to decoded JSON and schema boundaries. Handle expected failures explicitly. Remove unused imports. Comment only non-obvious decisions.
- **Maintainability** — Document the accepted wire format, error contract and authorization boundary in short docstrings. Avoid unrelated formatting, speculative optimization, flags and new configuration.
- **Security** — Treat replies as untrusted. Validate before consuming. Keep authorization in trusted server code and apply least privilege. No secrets in code, clients, fixtures, logs or reports. Never evaluate input or expose parser diagnostics.
- **Testing** — Use real decoding, validation, schema generation and turn boundaries. Use fixture callbacks only for application inputs. Cover success, edge and failure paths without weakening assertions or mocking the behavior under test.
- **Change control** — Inspect before editing. Preserve unrelated work and review tracked and untracked files. Report deviations with impact and approval. Never silently alter the agreed design.

## 11. Required inputs and outputs

The public entry point is **parse_agent_decision(response: str) -> AgentDecision**. Input is exactly one built-in str containing one JSON object. Count the complete original string, including whitespace, in Python characters. The inclusive maximum is 65,536. Normal surrounding JSON whitespace is allowed. No defaults, aliases, optional fields or extra top-level keys.

| Exact kind | Result model | Other required fields |
|---|---|---|
| tool | ToolDecision | name as a nonblank str, arguments as dict[str, Any] decoded from a JSON object |
| final | FinalDecision | answer as a nonblank str |
| blocked | BlockedDecision | reason as a nonblank str |

Three independent valid documents follow. Each line represents a separate response.

```jsonl
{"kind":"tool","name":"create_task","arguments":{"title":"Review change","description":"Review the proposed change for correctness.","department":"quality","priority":"normal"}}
{"kind":"final","answer":"The review is complete."}
{"kind":"blocked","reason":"The target repository was not supplied."}
```

Preserve nonblank text verbatim including meaningful surrounding spaces and case. Tool name matching remains exact downstream. Unknown names and empty argument objects are structurally valid. Nested JSON values are data, including keys named kind. Arguments may be invalid for a particular tool. The dispatcher owns that decision after permission checks. A final answer is an unverified proposal. A blocked reason conveys an obstacle and cannot change permissions or workflow state.

**agent_decision_json_schema() -> dict[str, Any]** returns a fresh validation schema with kind as discriminator and three mutually exclusive alternatives. Each variant requires its exact keys and forbids additional envelope properties. The arguments object remains open to tool-specific keys. No provider-specific claims.

## 12. Dependencies and integration requirements

Inspected pyproject.toml requires Python >=3.11 and Pydantic >=2,<3. uv.lock resolves Pydantic 2.14.4 and pydantic-core 2.50.5. Use existing uv tooling, standard library json, math, typing and unittest, and installed Pydantic v2. No new runtime or test packages, lock changes, migrations, database, environment variables, external services or network. Dan controls rollback of the four implementation paths together and preserves historical reports.

## 13. Error handling requirements

1. Reject a non-exact str or oversized response before parsing. Require one complete document with an object root. Preserve all existing JSON hooks including rejection of duplicate decoded names at any depth, nonstandard numeric constants and floating-point overflow.
2. Validate the discriminator and only its selected variant. Reject missing, extra, blank or incorrectly typed fields. Never convert a parse failure to a BlockedDecision.
3. At the new public parser boundary translate expected input failures, including ValueError and its JSON/Pydantic subclasses and RecursionError, into exact built-in ValueError with args equal to ("Invalid agent decision",). Suppress underlying exception display. Do not chain diagnostic text, include raw values or return partial data. A non-string passed as the response follows this same rule. Missing or extra function arguments retain native TypeError.
4. Keep the catch narrowly around decoding and validation. Do not catch unrelated programming errors, cancellation or BaseException. No retry, logging or state change. A failed call must not affect the next one.
5. Existing run_tool_turn continues mapping malformed legacy decisions to INVALID_ARGUMENTS and well-formed unavailable names to TOOL_UNAVAILABLE. Leave callback failures, cancellation, grant refresh and handler failures untouched.

## 14. Security requirements

Reject envelope-level attempts to supply credentials, role, permissions, identity, handlers, approval, status or mixed variants. Never execute nested instructions or treat an argument as a trusted control field. Do not add hidden reasoning or sensitive metadata to any model schema. Parsed content remains untrusted even after validation. No automatic publication of answers or reasons. Do not log raw replies, exceptions containing input, or decoded models. Use synthetic markers only. Do not claim authorization, run isolation or content safety from structural validation.

## 15. Testing instructions

**Coding agent writes the tests. Dan alone runs them.** Add exactly 18 discoverable unittest methods named test_v01_… through test_v18_… in tests/test_agent_decision.py. Use subTest for variants and IsolatedAsyncioTestCase for asynchronous cases. No test networking, other test-module imports or mocked validation. Use Section 11’s three documents as independent fixtures.

For every parser rejection below assert the exact error class and args in Section 13, no returned decision and no external action. Use literal JSON strings where dictionaries would collapse duplicate keys or hide invalid syntax. For valid cases check the exact result class and complete model_dump against independent expected values. Compare schemas by meaning, without assuming generated key order or definition names.

| ID · criterion | Setup and steps | Expected result and side effects |
|---|---|---|
| V01 · A | Parse the tool fixture and inspect all fields. | ToolDecision, exact name and original arguments. No tool invocation. |
| V02 · A | Parse a final answer with leading spaces, multilingual text, escaped newline and trailing spaces. Include a JSON-looking string inside the answer. | FinalDecision with exactly the decoded text. No recursive parsing. |
| V03 · A | Parse the blocked fixture and a reason containing apparent instructions and a tool name. | BlockedDecision with reason preserved and no action or permission change. |
| V04 · A,D | Parse unknown tool with {}, padded nonblank tool name and create_task with an intentionally incomplete object. Include nested kind, arrays, null, booleans and finite fractions. | Each is a structural ToolDecision. Names and nested values preserved. No registry or argument validation. |
| V05 · B | Remove kind from each fixture. Try null, false, number, array, object, empty, unknown, uppercase and padded tags. | Fixed rejection for every document, including an otherwise valid legacy call. |
| V06 · B | Remove each required payload field in turn. Combine answer with reason, tool with answer and blocked with name and arguments. | Reject all incomplete and mixed envelopes. No inference from payload. |
| V07 · B,D | Add one extra top-level field to each variant in separate trials, including role, agent_id, granted_permissions, handlers, approved, status and an arbitrary key. | Reject every addition even when false or null. |
| V08 · B | Replace name, answer and reason separately with empty, whitespace-only including Unicode whitespace, null, number, bool, array or object. | Reject without string coercion. |
| V09 · B | Replace arguments with null, true, number, list of key-value pairs, empty string and JSON-encoded object string. | Reject every non-object. Empty object remains valid as tested in V04. |
| V10 · B | Pass None, bytes, dict, str subclass, empty text, whitespace, truncated JSON, fenced JSON, scalar roots, a batch, trailing garbage and two joined valid documents. Separately omit the function argument and pass an extra argument. | Fixed rejection for invalid responses. Only binding errors raise native TypeError. |
| V11 · B | Repeat the same kind twice, conflicting kinds, escaped-equivalent answer keys, nested argument keys and a key in an object inside an array. | Reject all, including identical duplicate values. |
| V12 · B | Put NaN, Infinity, -Infinity, 1e999 and -1e999 inside arguments separately. Also parse a quoted “NaN” and a finite exponent. | Reject nonfinite values. Preserve the valid string and finite number. |
| V13 · B | Pad a valid non-ASCII final document with JSON whitespace to exactly 65,536 and then 65,537 characters. Check the shared and legacy module constants. | Exact limit accepted, one over rejected. Both constants equal 65,536. |
| V14 · B,D | Feed a syntactically broken document and a wrong-field document containing a synthetic private marker. Inspect str, repr and standard formatted traceback without locals. Then parse a valid final document. | Fixed error with no marker or displayed underlying diagnostics. Next call succeeds. Keep markers in variables outside the traceback call line. |
| V15 · A,C | Generate the validation schema. Resolve local references and inspect discriminator, alternatives, literal tags, required fields, types and extra-property rules. | Exactly three distinct tags mapped to their proper shapes. Closed envelopes, open arguments object. No identity or authorization fields. |
| V16 · C | Mutate a nested property in one schema and nested list in a parsed tool. Generate the schema again and parse the unchanged source again. | Neither mutation leaks. Fresh objects contain original values. |
| V17 · D | Run each tagged fixture unchanged through a fresh real Task 03 context with a permitted planner. Separately pass the equivalent untagged tool reply to the new parser. | Legacy turn returns exact invalid result for all three. One initial read, count and response only, zero handler calls. New parser rejects the untagged tool. |
| V18 · D,E | Through fresh bound contexts send the valid legacy tool document, then repeat with permission withdrawn during response. | First succeeds once with a typed CreateTaskArgs. Second returns exact unavailable result without handler entry. Both read twice, count once and respond once. |

For V17–V18 use AgentExecutionContext with run_id unique per case, project p1, task t1, planning.planner, objective “Review change”, assignment “Propose a follow-up”, empty facts, window 100 and reserve 20. Reader records all four identifiers and starts with frozenset({"tasks:create"}). Counter returns 50. Responder records the original visible create_task offer and returns the selected fixture. For revocation replace the snapshot with an empty frozenset during response. Use a recording async handler returning a synthetic private dictionary. The legacy fixture removes only kind from Section 11’s tool object. Assert ordered callback events, exact scope, valid arguments on success and absence of private data. Compare against these independent literal results.

| Legacy outcome | Exact serialized string |
|---|---|
| Invalid | `{"ok":false,"error":{"code":"INVALID_ARGUMENTS","message":"Invalid tool arguments."}}` |
| Success | `{"ok":true}` |
| Unavailable | `{"ok":false,"error":{"code":"TOOL_UNAVAILABLE","message":"Tool unavailable."}}` |

Inspect shared hooks, size check before JSON decoding, narrow recursion failure handling, single adapter construction, single decode and absence of execution imports in the parser. Existing U06–U09 cover transport regressions. U15–U17 and X15–X16 cover cancellation, overlapping turns and callback guards. No new shared mutable run state, database, authentication service, provider or retry path exists. No new concurrent write or timing benchmark is justified.

**Handoff for Dan** — Provide verified checkout root, HEAD, Git blob fingerprints for all four source/test paths, prerequisites, IDs, expected counts and the commands below. From the Moonlight root in WSL using the existing locked uv environment, Dan runs each command and immediately captures its exit code.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_agent_decision.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expect 18 focused and 178 total including focused on the reviewed baseline. Both must exit 0 with no failures, errors or skips. Ask for actual discovery, pass, failure, error and skip counts, warnings, exit statuses and sanitized diagnostics. Say **Awaiting Dan’s test results** and stop. Never launch tests, CI, benchmarks or verification scripts. Reconcile discovery differences. Separate environment failures from product and test defects. Following relevant edits, refresh fingerprints and request fresh results for both runs. Zero discovery, stale evidence and unexpected skips cannot establish completion.

## 16. Expected results and gains

A caller can distinguish a proposed tool from an answer or blocker without inspecting arbitrary prose. A malformed result is an input failure. The old tool-only path retains its permission checks and public output. The schema gives the future loop a single validation boundary. Automatic routing, verification of answer quality and actual run termination remain future work.

## 17. Acceptance criteria

| ID | Pass condition | Evidence |
|---|---|---|
| A | Three exact typed variants with preserved data and no implied authority | V01–V04, V15 and model inspection |
| B | Strict, bounded, unambiguous parsing with fixed safe errors | V05–V14 and inspection of the shared decoder and error boundary |
| C | Schema accurately reflects the three shapes and results remain independent | V15–V16 and adapter inspection |
| D | No implicit dispatch, cross-format fallback or permission bypass | V04, V07, V14, V17–V18 and call-site review |
| E | Only approved changes, no regressions and matching evidence | V18, actual diff including untracked files, approvals, fingerprints and both runs including all 160 prior tests |

## 18. Completion checklist

- [ ] Confirm contract approval and separate implementation approval covering the latest understanding report. Inspect all changes and record any approved deviations.
- [ ] Match criteria A–E to direct inspection and Dan’s execution evidence separately. Preserve existing tests, callback ordering, error boundaries and output strings.
- [ ] First create docs/implementation/module-02/task-04/task_completed_summary.md. Document what changed, how and why, every created, modified or deleted file and purpose, approval references, revision, fingerprints, commands, counts, exits, warnings, edge cases, security, regression results, deviations with reasons and approval, remaining issues, limitations, unverified behavior and technical debt.
- [ ] Use exactly one supported status. COMPLETED requires all mandatory criteria. COMPLETED WITH KNOWN ISSUES requires all mandatory criteria and documented nonblocking issues. BLOCKED covers missing evidence or decisions. FAILED covers demonstrated unmet requirements. Preserve the report and later corrections.
- [ ] Only after that report exists, the coding agent must ask Dan for explicit approval to update **both** docs/implementation/module-02/checklist.md and docs/implementation/module-02/checklist_completion_summary.md. Stop and wait. No edits to either before this separate approval. Documentation permission does not establish task acceptance.
- [ ] Once authorized, if either record omits earlier work, inspect Section 18 of every relevant prior contract at docs/implementation/module-02/task-01/task.md, docs/implementation/module-02/task-02/task.md and docs/implementation/module-02/task-03/task.md. Cross-reference each with its sibling task_completed_summary.md, Dan’s approvals and separate acceptance decisions. Identify missing or inconsistent evidence and ask Dan before recording affected outcomes.
- [ ] Update both records with verified outcomes, status and approval history. Preserve prior entries and locked order. Distinguish implementation approval, documentation approval, independent review and final acceptance. Dan accepted Task 02 when requesting Task 03 and Task 03 when requesting Task 04. If the coding agent cannot verify a decision, obtain clarification. Never invent approvals or mark unverified work complete.
- [ ] Leave Task 04 acceptance pending until Dan explicitly accepts it. Stop after authorized record updates. No Task 05 assignment or checklist closeout.

## 19. Known constraints and assumptions

The kind labels, field names, fixed parser error, shared decoder extraction and generated validation schema are proposed for Dan’s approval. Existing legacy responses remain untagged. The character cap limits document length independently of provider token usage. The parser validates structure only. Model content may be inaccurate, malicious or sensitive. JSON Schema alone cannot enforce every transport and semantic rule. This task introduces no live provider guarantees. Pause before expanding scope if a local implementation already exists, a dependency differs materially, the protocol conflicts with another approved decision or an additional file is required.
