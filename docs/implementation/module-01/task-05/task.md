# Moonlight · Module 01 · Task 05 of 08
# Enforce tool permissions before dispatch

**Proposed contract for Dan’s review.** Plan approval permits the understanding stage only. Follow AGENTS.md. Stop after the understanding report. Dan must separately approve implementation of this exact task.

## 1. Task overview

Add one authorization check to the existing async dispatcher. A registered tool may run only when the trusted application supplies its exact required permission for this call. Keep all executable handlers inside offline tests.

Reviewed [main at 968ffe8](https://github.com/danishshaikh06/Moonlight/tree/968ffe881b4d8ca39a6c17b0bd04148224d7d88f). The uploaded Task 04 report matches the committed report. The dispatcher and test blobs match its handoff IDs. Dan reported 15 dispatcher tests and 48 total passing, both exit 0. These are baseline results only. The Task 04 contract assigns authorization to Task 05. A separate module checklist at docs/implementation/module-01/checklist.md could not be verified.

## 2. Objective and purpose

The registry declares that create_task requires tasks:create. Today a valid payload and a callable binding suffice to run it. Enforce that declaration so a future worker with read-only access cannot create a task by constructing valid arguments. This task checks supplied grants. The application remains responsible for deciding who receives them.

## 3. Scope of implementation

Change only the dispatcher and its existing tests after approval. Add the two task records at their respective stages. Preserve every authorized Task 04 behavior and the public tool schema. No operational wiring, database, network, configuration, provider, authentication system, task creation or deployment changes.

## 4. What to do

- Require a keyword-only granted_permissions argument on every dispatch, including test calls.
- Resolve the tool using the existing registry. Enforce spec.required_permission before touching the argument container or handler mapping.
- Deny absent grants, reject malformed authority and prevent grants from leaking between calls. Keep unknown tools unexecutable.
- Keep the existing dispatcher as the single entry point. Document the caller’s responsibility in its docstring. Extend the offline suite with P01–P12.

## 5. How to do it

1. Read sections 7–8, inspect the checkout and search for all dispatch_tool references, including aliases and wrappers. Record unexpected consumers or conflicting changes. Produce only the understanding report and stop.
2. After separate approval, recheck the working tree. Add the required parameter from section 11. Retain the existing _ToolHandler alias, return type and coroutine. Replace the outdated docstring statement that enforcement is entirely external.
3. Keep the exact built-in str tool-name check and one indexed TOOL_REGISTRY lookup. Missing required keywords fail during Python argument binding before the body executes.
4. For a resolved name, require an exact built-in frozenset. Require every member to be an exact built-in str with nonempty content and no leading or trailing whitespace. Reject subclasses and invalid members even if another member would authorize. Check types before string operations. Never coerce or normalize.
5. Check the registry requirement for the same plain, nonempty, trim-stable string shape. Invalid metadata is a configuration failure. Use the registry value directly for exact, case-sensitive membership. Deny on a miss. All other well-formed strings are opaque and grant no implied privileges.
6. Only once authorized, keep the original dictionary check, single model_validate call, matching handler lookup, callable check and single direct await. Return the original result object. Never forward grants to the handler.
7. Migrate D01–D15, including the shared rejection helper, cancellation and overlapping tasks. Supply an explicit test-only immutable grant containing tasks:create. D15 must provide valid grants in both subtests so that omitting or passing handlers positionally remains the sole binding error in each case. Preserve the intent and assertions of every earlier test.
8. Write section 15 tests, inspect the diff and hand off to Dan. Wait for his evidence before closing the task.

## 6. What NOT to do

- No default grants, bypass flags, special treatment for managers, wildcard matching, prefix matching, substring matching or permissions derived from payloads, prompts, tool descriptions or handler availability.
- Never use the registry requirement itself to populate the caller’s grants. Never hardcode create_task or tasks:create in production dispatch logic.
- No second registry, policy engine, context class, global permissions, cached decisions, middleware, dependency additions or new module. No mutable default or copied handler map.
- No edits to the schema, registry, CLI, generated schema, lockfile or earlier reports. No transport error conversion, exception wrapping, retries, audit infrastructure or Task 06 work.
- Do not install packages, run tests, invoke CI, change branches, stage, commit, push, open PRs or discard local edits. Do not create placeholders.

## 7. Existing files and components to inspect

| Repository path | Read for |
|---|---|
| AGENTS.md and any applicable nested instructions | Roles, read-only Git policy, evidence and stops |
| docs/implementation/module-01/task-01/ through task-04/ | Previous completion reports, Task 04 contract and understanding report, authorization deferral and regression evidence |
| src/moonlight/tool_registry.py | Frozen ToolSpec, mapping proxy and required_permission |
| src/moonlight/schemas.py | Strict CreateTaskArgs, extra fields forbidden, blank-text validator |
| src/moonlight/tool_dispatcher.py | Exact checks, error messages, binding lookup and direct await |
| tests/test_tool_dispatcher.py | VALID_PAYLOAD, RecordingHandler, WAIT_TIMEOUT, ToolDispatcherTests, D01–D15 |
| src/moonlight/__init__.py, pyproject.toml, uv.lock | CLI boundary, supported Python, test tooling and locked packages |

Inspect git status --short, git diff and git diff --cached without changing Git state. Review untracked files too. If local work conflicts, an operational caller exists, or an earlier approval is unclear, identify the issue and wait for Dan before expanding scope.

## 8. Files expected to be created or modified

All paths are relative to the Moonlight repository root. Only one new directory is needed.

| Directory | File | Owner and action |
|---|---|---|
| docs/implementation/module-01/task-05/ | task.md | Dan creates this directory and places this contract here. Coding agent reads only. |
| docs/implementation/module-01/task-05/ | task_summary.md | Coding agent creates before implementation, then stops. |
| src/moonlight/ | tool_dispatcher.py | Modify existing file after approval. |
| tests/ | test_tool_dispatcher.py | Modify existing file after approval. |
| docs/implementation/module-01/task-05/ | task_completed_summary.md | Coding agent creates at evidence review or documented blocker, then stops. |

No deletions. Preserve existing records. If a record already exists, establish the pending stage with Dan.

The short understanding report must cover eleven items in order. Give the objective, observable behavior, approach, files to modify, files to create, engineering practices, exclusions, tests and Dan’s commands, expected results, concerns and proposed deviations. Use “None” when applicable. Explain why D15 needs adjustment. End with **Awaiting Dan’s approval to implement this task.** End the turn. After corrections revise only this report and stop again.

## 9. Architectural requirements

**Decision for approval.** Pass an immutable snapshot of effective permissions to each invocation. This intentionally breaks calls that omit authority. Existing test callers must migrate. A separate identity or role object would introduce policy decisions the current dispatcher cannot substantiate. Future application code must authenticate the caller, scope grants to the active task and project, and supply the snapshot separately from model data.

The registry owns requirements. The application owns grants. The dispatcher compares them. No component in this task issues grants. A handler binding alone conveys no permission. Authorization happens once per call before payload validation, including repeated calls for the same tool. A permission change affects the next snapshot. This does not revoke a handler already in progress.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Keep the check local and readable. A small private predicate for the shared string rule is acceptable. Avoid duplicate checks or speculative extension points.
- **Architecture.** Preserve the one-way dispatcher → registry → schemas dependency. Keep both trusted inputs explicit and per-call. Reuse the existing validator and handler type.
- **Quality.** Use typed signatures, meaningful names, fixed error messages and direct control flow. Explain only non-obvious ordering or trust decisions. Remove unused imports and dead code introduced by this change.
- **Maintainability.** Match repository style. Update the dispatcher docstring within scope. Do not reformat unrelated lines. Validate the grant collection in at most one pass, then use set membership. Avoid sorting, copying, schema generation and I/O.
- **Security.** Enforce least privilege in application code. Keep secrets out of code, logs, errors and fixtures. Treat all model fields as untrusted. Never rely on assertions to enforce permissions.
- **Testing.** Use unittest and real registry/model behavior for normal cases. Keep previous negative tests meaningful. Use deterministic synchronization, bounded waits and cleanup. Never weaken assertions to obtain green results.
- **Change management.** Protect existing work and review each changed line. Explain significant deviations and wait for explicit approval before changing scope, API or architecture.

## 11. Required inputs and outputs

Target interface, shown as a signature only.

```python
async def dispatch_tool(
    tool_name: str,
    arguments: dict[str, Any],
    *,
    handlers: Mapping[str, _ToolHandler],
    granted_permissions: frozenset[str],
) -> dict[str, Any]
```

| Input | Source and contract |
|---|---|
| tool_name | Untrusted exact registry key, plain string |
| arguments | Untrusted decoded plain dictionary, unchanged CreateTaskArgs fields title, description, department and priority |
| handlers | Trusted application mapping, existing keyword-only contract |
| granted_permissions | Required trusted keyword-only immutable snapshot. Empty means no authority. Example allowed value is frozenset({"tasks:create"}). |

On success the existing handler receives only the validated model and its dictionary is returned by identity. On failure raise the section 13 exception. No status envelope, new JSON field, database row or response schema.

## 12. Dependencies and integration requirements

Use the existing Python ≥3.11 project, uv lock, standard library and Pydantic 2.x. Reviewed lock resolves Pydantic 2.14.4 and pydantic-core 2.50.5. No dependency, environment variable, migration or package export changes. Keep tests offline. No live handlers until application authorization, safe boundary handling and operational services are separately approved.

Design references for review are the [OWASP authorization guidance](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) and [Python set types](https://docs.python.org/3.11/library/stdtypes.html#set-types-set-frozenset). The exact types and exception messages below are Moonlight decisions.

## 13. Error handling requirements

Apply the first applicable outcome in this order. Intentional invalid-input tests should isolate one violation unless testing precedence.

| Condition | Required outcome |
|---|---|
| Omitted required keyword or positional use | Python binding TypeError. Do not assert interpreter wording. |
| Bad name type or unknown key | Preserve existing TypeError or KeyError respectively. |
| Wrong grant container or member type | TypeError with “Invalid granted permissions” |
| Blank or outer-whitespace grant string | TypeError with “Invalid granted permissions” |
| Invalid registry requirement type or blank/outer-whitespace value | RuntimeError with “Invalid tool permission configuration” |
| Required grant absent, including empty set | PermissionError with “Tool permission denied” |
| Authorized but invalid arguments or unavailable binding | Preserve Task 04 TypeError, Pydantic ValidationError or RuntimeError and existing messages. |
| Handler failure or cancellation | Preserve original exception or cancellation without retry or reclassification. |

No denied request may inspect arguments, resolve a binding or invoke a handler. Never catch broad exceptions to translate unrelated failures into permission denials.

## 14. Security requirements

Only trusted Python wiring supplies the separate grants keyword. Never unpack an untrusted request into dispatcher keyword arguments. Reject forged extra fields through the existing model when authorized. When unauthorized, reject before validating any fields. Do not include payloads, grant names, tool names or identities in new error messages. Keep internal errors away from external clients pending the later transport contract.

This check cannot authenticate Python callers, isolate hostile in-process code or enforce resource ownership. A caller that constructs its own grants can assert any authority. Keep this function internal and disconnected from live operations.

## 15. Testing instructions

**Coding agent writes test code only. Dan runs all tests.** Add exactly twelve new async unittest methods named test_p01_… through test_p12_… in ToolDispatcherTests. Use subTest for variants. Reuse VALID_PAYLOAD.copy() and RecordingHandler with fresh state. Supply both trusted keywords unless deliberately testing binding. For every rejection verify zero handler calls. Check exact new exception messages. Avoid mocking the dispatcher, validator or membership decision.

| ID and purpose | How to exercise | Expected evidence |
|---|---|---|
| P01 Exact authorization | Supply tasks:create alone, then alongside tasks:read with a real recorder. | Each valid call awaits once with CreateTaskArgs only and returns the same dictionary. |
| P02 No authority | Try empty frozenset and unrelated tasks:read separately with valid arguments and a callable. | Generic PermissionError for both. |
| P03 No implied privileges | Try each of *, tasks:*, tasks, tasks:create:extra, TASKS:CREATE and admin as the sole grant. | Each denied. No normalization, wildcard or role bypass. |
| P04 Binding contract | Omit granted_permissions, then pass it as third positional argument with handlers supplied by keyword. | Both raise binding TypeError. |
| P05 Container shape | Supply None, raw string, list, tuple, mutable set, dict and frozenset subclass containing the right grant where possible. | Fixed invalid-grants TypeError for each. |
| P06 Member shape | Combine a valid grant with each of None, integer, str subclass with a distinct value, empty string, spaces, leading or trailing whitespace. | Fixed invalid-grants TypeError even with the valid grant present. |
| P07 Denial precedence | With no grants try a list, empty dict, invalid field and valid payload. Supply a test mapping whose get and indexing raise AssertionError and record access. | PermissionError every time. No binding reads. Invalid data never yields validation errors. |
| P08 Forged authority | Insert granted_permissions, permissions or required_permission separately into an otherwise valid payload. Try empty and valid trusted grants. | Empty grants yield PermissionError. Authorized calls yield ValidationError with extra_forbidden at the forged field. |
| P09 Registry precedence | With malformed grant container and bad arguments, try a non-string name then an unknown string with a handler bound to that name. | Original name TypeError then KeyError for the unknown key. |
| P10 Registry controls policy | Temporarily rebind only moonlight.tool_dispatcher.TOOL_REGISTRY with unittest.mock.patch to an isolated mapping. Use dataclasses.replace on the real spec with a different requirement. Try old and new grants separately. Then substitute None, empty, whitespace and padded requirements. Restore on exit. | Old grant denied, changed exact grant succeeds once. Each malformed requirement raises the fixed configuration RuntimeError. Original registry object and contents intact. |
| P11 Sequential isolation | Send authorized, denied, authorized requests using one tool, payload and recorder. Include private sentinels in the denied title and unrelated grant. | Only two calls. Middle exception has exactly the generic message and contains neither sentinel. Input and bindings remain unchanged. |
| P12 Concurrent isolation | Pause an authorized handler using asyncio.Event after entry. While paused, dispatch the same name with empty grants and a separate recorder. Release in finally and gather pending tasks with WAIT_TIMEOUT bounds, following D14. | Denied call finishes before release with PermissionError and zero calls. Authorized call finishes once with its own result. No leaked tasks or shared grants. |

P10 changes only a test-local reference for metadata cases unavailable in the live registry. Restore it before any concurrent test. D01–D15 cover authorized validation boundaries, binding failures, dependency exceptions, cancellation and regression. Review the source for a single linear grant check, one membership decision, no extra awaits and no access to arguments before authorization. No timing threshold. Authentication, database consistency, network failure and persistent concurrency have no implementation path here.

**Handoff for Dan** — From the repository root in WSL with uv, compatible Python and the locked environment, run these commands individually and capture each immediate exit code.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expected on this baseline are 27 focused and 60 total passing, exit 0 for both, no failures, errors or skips. Reconcile any discovery drift by test ID. Include reviewed revision and file fingerprints, commands, expected counts and the request for actual counts, exits and sanitized failures. Say **Awaiting Dan’s test results** and stop. Changes after a run invalidate affected evidence. Diagnose failures with Dan and request fresh results after approved fixes.

## 16. Expected results and gains

Moonlight can enforce the registry’s permission on every call without a second policy table. A read-only worker’s valid create_task proposal stops before handler lookup. A worker with tasks:create still goes through full validation and one await. A future agent loop can use the same interface for workers with different grants.

## 17. Acceptance criteria

| Criterion | Evidence required |
|---|---|
| A. Authority is mandatory and comes from the application | Signature and source review, P01–P06, P08 and D15 |
| B. Registry determines permission and rejection order | Source inspection, P07–P10 and zero denied calls |
| C. No state leakage or permission disclosure in new errors | P11–P12 and inspection of error paths and module state |
| D. Authorized behavior and previous functionality survive | D01–D15 and Dan’s focused and full results matching reviewed files |
| E. Scope and approvals respected | Approval record, read-only Git review, allowed paths only and evidence-backed closeout |

## 18. Completion checklist

- [ ] Dan approved the task and separately approved the latest understanding report before code edits.
- [ ] Recheck tracked and untracked changes, preserve unrelated work and verify only section 8 paths were touched for this task.
- [ ] Inspect dispatch ordering, exact membership, unchanged registry and schema, and all migrated callers.
- [ ] Hand Dan the test commands and wait. Match returned evidence to the reviewed revision and diff.
- [ ] In task_completed_summary.md describe implementation, approach, functionality and every created, modified or deleted file with purpose.
- [ ] Map A–E to manual review and Dan’s test evidence separately. Include security, edge cases, regressions, failures, deviations with reasons and approval, outstanding bugs, limitations, unverified work and technical debt.
- [ ] Select exactly one status under AGENTS.md from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required verification blocks completion. Never claim success from inspection alone.
- [ ] Stop after the report. Wait for Dan. No Task 06 or checklist closeout.

## 19. Known constraints and assumptions

The exact frozenset interface, check ordering and fixed internal errors are decisions for Dan’s approval. No production grant issuer exists in the reviewed path. The caller must compute fresh effective permissions for each operation. This task has no role inheritance, user authentication, resource policy, human approval workflow, cross-request deduplication or transport sanitation. Raise any material checkout discrepancy in the understanding report before proceeding.
