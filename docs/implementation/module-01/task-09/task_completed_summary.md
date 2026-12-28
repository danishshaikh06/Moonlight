# Moonlight Module 01 Task 09 completion report

## 1. Implementation summary

`run_tool_turn` connects the scoped request builder, the dispatcher and the serializer in one offline operation. It budgets the request, captures the advertised tool names and calls the async responder once. It accepts one bounded JSON tool decision. An advertised name proceeds with a fresh grant read, and the dispatcher authorizes and validates the call before invoking a trusted handler at most once. The serializer returns status-only success or a canonical failure. Callback errors and cancellation propagate across the turn.

## 2. Files changed

| Action | Path | Purpose |
|---|---|---|
| Modified | `src/moonlight/tool_dispatcher.py` | Promote `_ToolHandler` to `ToolHandler` and `_failure` to `tool_failure`, update their references and document the factory for trusted error codes. |
| Created | `src/moonlight/tool_turn.py` | Add the public async integration and private JSON decoding helpers. |
| Created | `tests/test_tool_turn.py` | Exercise the actual integration with deterministic callbacks in 18 offline scenarios. |
| Created | `docs/implementation/module-01/task-09/task_completed_summary.md` | Record evidence and the verified implementation outcome. |

No deletions.

## 3. Verification

### Dan’s test results

Dan ran both commands from `/home/danish/projects/Multi-Agent-System/moonlight` in WSL with uv and the locked environment. The console output records `OK` and the immediate exit code for both runs. No warnings were reported in the supplied output.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_turn.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

| Run | Test IDs | Collected | Passed | Failures | Errors | Skips | Exit |
|---|---|---:|---:|---:|---:|---:|---:|
| Focused | U01–U18 | 18 | 18 | 0 | 0 | 0 | 0 |
| Full | U01–U18, T01–T12, S01–S10, R01–R11, D01–D15, P01–P12, E01–E14, J01–J12, M01–M14 | 118 | 118 | 0 | 0 | 0 | 0 |

### Manual review

The reviewed base revision was `7c16bda59f6555f7ba12a9f40e64056ece6a9e83`. The three implementation and test file fingerprints matched the handoff after Dan supplied the results. The scope review accounted for the existing untracked Task 09 contract and understanding report. Earlier assertions, dependencies, configuration and the CLI were preserved.

| File | Git blob fingerprint |
|---|---|
| `src/moonlight/tool_dispatcher.py` | `596b03381c79296e822251f337c67eba284f2500` |
| `src/moonlight/tool_turn.py` | `b5554690717012b7bfd1dab04edb04f263fb2f9e` |
| `tests/test_tool_turn.py` | `ac7ce85988e4d00f3380e908140e360b5e23e895` |

Inspection confirmed that the exact string type and character cap are checked before decoding. The decoder hooks reject repeated keys before constructing each object, reject nonstandard numeric constants and reject floats that become nonfinite. Ordinary integer decoding uses Python’s default. The `ValueError` and `RecursionError` boundary covers decoding only. The source contains one guarded dispatch call and one serializer call. Serializer errors propagate outside the decoder boundary without replay. The latter checks were by inspection, with the J tests covering existing serializer behavior.

### Acceptance criteria

| Criterion | Evidence and outcome |
|---|---|
| A. Request reaches one fixture only after budgeting | Met. U01–U02, U14 and U17–U18 passed. U01 observed initial grant read, count, response, fresh grant read and handler entry in order. Equality fit the budget. Overflow and counter failure stopped before the responder. Responder failure propagated after one attempt. |
| B. Visibility and current authority both required | Met. U03–U05, U10, U13 and U16 passed. The source captures advertised names before the await. Mutating the request and adding a grant could not authorize a hidden tool. Revocation stopped valid and empty argument objects alike before field validation. Authorized argument variants reached the real schema. Overlapping turns kept context and authority separate. |
| C. Exactly one bounded, unambiguous decision | Met. U06–U09 passed. Invalid documents and envelopes, duplicate and escaped-equivalent keys, nonfinite numbers and over-limit input were rejected without dispatch. A 65,536-character document with trailing JSON whitespace was accepted. The recursion handler and decoder hooks were also reviewed by inspection. |
| D. Existing output policy, cancellation and invocation count preserved | Met. U01, U10–U12, U15–U16 and all D, E and J regressions passed. Success omitted private and opaque handler data. Binding and handler faults produced fixed results without replay. Cancellation propagated during response and during handler execution, with the expected entry counts and cleanup. |
| E. Integrated offline demonstration and scope | Met. The focused and full runs passed, including the 100 pre-existing tests. The reviewed implementation stayed within the authorized paths, and the three fingerprints match the reviewed handoff. Dan explicitly approved implementation for the contract and latest understanding report before code edits. |

## 4. Deviations

None. The Task 09 contract and latest understanding report received explicit implementation approval. The two checklist records require separate documentation approval under Section 18. Task acceptance is a separate decision for Dan.

## 5. Remaining issues

Known implementation bugs or technical debt identified during review. None.

The offline evidence covers a trusted fixture returning untrusted JSON and in-memory handlers. The application owns authentication, grant issuance and callback wiring. The character cap is independent of provider output token accounting. The turn provides no process isolation, rollback or cross-request deduplication. Live provider behavior and persistent task creation remain outside the contract.

## 6. Final status

COMPLETED
