# Moonlight Module 01 Task 08 completion report

## 1. Implementation summary

Task 08 builds a scoped, provider-neutral model request from a frozen, keyword-only `AgentContext`, effective grants and an explicit token budget. `build_model_request` projects role instructions and task data into separate fields, omits internal IDs and grants, and advertises only registered tools with an exact matching grant. The builder gives the complete request to the trusted counter once. It accepts a request that exactly fits the input budget and rejects overflow without truncating any content. The dispatcher independently checks current grants before validating arguments or looking up a handler.

## 2. Files changed

| Action | Path | Reason |
|---|---|---|
| Created | `src/moonlight/model_request.py` | Define the immutable context, typed request shapes, permission-filtered projection and token budget enforcement. |
| Modified | `src/moonlight/tool_registry.py` | Move the existing permission-string predicate and expose shared snapshot validation and exact membership checks. |
| Modified | `src/moonlight/tool_dispatcher.py` | Use the shared permission checks while preserving lookup order, errors and the dispatch and result APIs. |
| Created | `tests/test_model_request.py` | Add the 14 offline scenarios M01–M14 using the real registry and dispatcher where applicable. |
| Created | `docs/implementation/module-01/task-08/task_completed_summary.md` | Record verification evidence and the implementation outcome. |

No deletions.

## 3. Verification

### Dan’s test results

Dan ran both commands from `/home/danish/projects/Multi-Agent-System/moonlight` in WSL with uv and the locked environment. The submitted console output included an immediate exit status after each run.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_model_request.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

| Run | Test IDs | Collected | Passed | Failures | Errors | Skipped | Exit |
|---|---|---:|---:|---:|---:|---:|---:|
| Focused | M01–M14 | 14 | 14 | 0 | 0 | 0 | 0 |
| Full | M01–M14, T01–T12, S01–S10, R01–R11, D01–D15, P01–P12, E01–E14, J01–J12 | 100 | 100 | 0 | 0 | 0 | 0 |

### Manual review

The base revision was `60e5523fa7523ab2ee38d2723be93fa3c441ca69`. All four implementation and test file fingerprints matched the test handoff. The reviewed tracked and untracked changes before creating this report were limited to those four files.

| Reviewed file | Git blob fingerprint |
|---|---|
| `src/moonlight/tool_registry.py` | `9d4824d14494ced00fb652a37b940a96d9fb6442` |
| `src/moonlight/tool_dispatcher.py` | `e4642b2a56f21dbb721f7bd426088f402f20c9a1` |
| `src/moonlight/model_request.py` | `9652c5eb3861f8ccd8e9adea0a561635d5588e43` |
| `tests/test_model_request.py` | `8e2f9f6dccc9624606e9fc143c911b8ed5910438` |

Source inspection confirmed that grants are validated once before iterating the registry, including when it is empty. Each entry's permission is checked before its schema factory is called. The allowed factory call has no exception wrapper, so factory errors propagate unchanged. These checks were inspection-only as specified. P10 exercises malformed registry permission metadata through the existing raw dispatcher path.

### Acceptance criteria

| Criterion | Evidence and outcome |
|---|---|
| A. Exact scoped context and separation of instructions | Met. M01, M05–M08 and M14 passed. Tests and field inspection confirmed the exact request shape, omission of internal IDs and grants, verbatim task text including embedded instructions, context validation, and independent request data across interleaved builds. |
| B. Tool visibility and execution authorization | Met. M02–M04 and P01–P12 passed, covering the real schema, exact membership, malformed grants and dispatch precedence. M13 verified that a previously advertised tool was denied with `TOOL_UNAVAILABLE` after current grants were removed and that the handler was never invoked. |
| C. Complete request counted once and overflow rejected | Met. M09–M12 passed. Invalid inputs failed in the required order, the full candidate reached the counter once, and visible tool schemas affected the budget. Counts of 79 and 80 fit with a window of 100 and reserve of 20, while 81 was rejected. Invalid counts raised the specified errors and the original counter exception propagated without a retry. |
| D. Regression and scope control | Met. Dan’s full run passed all 100 tests, including the 86 earlier tests. Diff review confirmed that earlier tests, dependencies, configuration and the CLI entry point were preserved and that changes stayed within the approved file list. |

## 4. Deviations

None. Dan explicitly approved implementation of the Task 08 contract and latest `task_summary.md` before code changes. Section 18 requires separate approval to update the two module checklist records. Task acceptance remains Dan’s decision.

## 5. Remaining issues

Known bugs and technical debt identified during review. None.

The trusted application remains responsible for choosing the role prompt, scoping facts and supplying effective grants. Task content may still contain sensitive or misleading text. Token accounting depends on the supplied counter. Actual provider framing and token counts are outside this offline verification.

## 6. Final status

COMPLETED
