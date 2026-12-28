# Moonlight Module 01 Task 05 completion report

## 1. Implementation summary

The dispatcher now requires a trusted, keyword-only `granted_permissions` snapshot for each call. It checks the tool name and registry key, validates the exact built-in `frozenset` and each permission string, then checks the registry requirement and exact membership. Denied calls stop before argument inspection or binding lookup. Authorized calls retain one validation and one direct handler await, with the original result, exceptions and cancellation reaching the internal caller.

## 2. Files changed

| Path | Action and purpose |
| --- | --- |
| `docs/implementation/module-01/task-05/task_summary.md` | Created during the understanding stage to record scope, the D15 migration and planned verification. |
| `src/moonlight/tool_dispatcher.py` | Added the required grant snapshot, permission checks and updated caller documentation. |
| `tests/test_tool_dispatcher.py` | Migrated D01–D15 to provide explicit grants and added offline permission tests P01–P12. |
| `docs/implementation/module-01/task-05/task_completed_summary.md` | Created at closeout to record the implementation and evidence. |

Deleted files. None. Dan supplied the Task 05 contract.

## 3. Verification

### Manual inspection

HEAD remained `968ffe881b4d8ca39a6c17b0bd04148224d7d88f`. Read-only Git inspection showed that the only tracked changes are the dispatcher and its test file. Their blob IDs match the test handoff. The registry, schemas, CLI, dependency files and prior records match the baseline.

| File | Reviewed Git blob ID |
| --- | --- |
| `src/moonlight/tool_dispatcher.py` | `6ccbd831aac3a4740828fcb7d95b5c2b1e5b0b9a` |
| `tests/test_tool_dispatcher.py` | `fe5b735f2c5a99e8d32f76eb2762cd74e963bc6d` |

Dan approved the contract and P10’s test exception for the understanding stage, then explicitly approved implementation against the latest understanding report before code edits.

### Dan’s test results

Dan ran both commands from the Moonlight repository root in WSL. The workspace’s uv virtual environment metadata records CPython 3.11.9.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

| Run | Coverage | Discovered and passed | Failures, errors, skips | Exit code | Time |
| --- | --- | --- | --- | --- | --- |
| Focused | D01–D15 and P01–P12 | 27 | 0, 0, 0 | 0 | 0.051 s |
| Full | D01–D15, P01–P12, R01–R11, S01–S10 and T01–T12 | 60 | 0, 0, 0 | 0 | 0.300 s |

Both runs reported `OK` with no warnings in the supplied transcript. The full run includes the focused tests.

| Criterion | Manual review | Dan’s test evidence |
| --- | --- | --- |
| A. Mandatory authority from the application | The signature requires a keyword-only snapshot with no default. The handler receives only the validated model. | Met. P01–P06 verify matching grants, denials, keyword binding and exact container and member types. P08 rejects forged authority. D15 isolates the existing handler keyword requirement. |
| B. Registry determines permission and rejection order | Source checks the exact tool name and registry first, validates grants in at most one pass, then checks the registry requirement and exact membership before touching arguments or bindings. | Met. P07–P10 cover denial precedence, zero binding reads, forged fields, unknown keys and changed or malformed registry requirements. Denied calls leave their handlers untouched. |
| C. No state leakage or permission disclosure | Grants stay local to each call. The new exception messages are fixed strings. | Met. P11 checks sequential calls and confirms the denial message omits both sentinels. P12 verifies overlapping authorized and denied calls remain independent with bounded cleanup. |
| D. Authorized behavior and prior functionality survive | The original argument validation, matching callable lookup and direct await remain in the authorized path. | Met. D01–D15 verify the authorized dispatch path, validation and binding failures, result and exception identity, cancellation and concurrent bindings. The full run also passes the 33 schema and registry regressions. |
| E. Scope and approvals respected | The reviewed paths, staged reports and separate approvals match the contract. | Met. Both runs match the reviewed files and report all required IDs and exit codes. |

## 4. Deviations

None from the task contract. Dan approved a P10-only exception to the root mocking rule. P10 temporarily rebinds the dispatcher’s registry reference to exercise alternate and malformed metadata, then verifies the original mapping and entry are intact.

## 5. Remaining issues

None within Task 05. The application remains responsible for authenticating callers, scoping and issuing fresh grants, and handling internal errors at the transport boundary. A new permission snapshot affects the next call. A handler already in progress continues under its original authorization decision.

## 6. Final status

COMPLETED
