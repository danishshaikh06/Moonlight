# Moonlight Module 02 Task 04 understanding report

1. **Task ID and objective.** Module 02 Task 04 gives callers one strict parser for three tagged agent proposals so future code can distinguish a tool request, final answer and blocker before choosing an action.
2. **Observable functionality.** `parse_agent_decision` returns exactly `ToolDecision`, `FinalDecision` or `BlockedDecision` with the required fields for its `kind`. It preserves nonblank text and nested argument data. Malformed input raises built-in `ValueError("Invalid agent decision")` with underlying diagnostics suppressed. `agent_decision_json_schema()` returns a fresh validation schema with three closed envelope shapes and open tool arguments.
3. **Implementation approach.** After separate approval and a checkout recheck, extract the existing exact-string check, inclusive 65,536-character cap, JSON hooks and object-root check into `decode_decision_object`. Keep legacy envelope validation in `tool_turn.py` and retain `tool_turn.MAX_DECISION_CHARS`. Define strict, extra-forbidden Pydantic models with required literal tags and reusable nonblank text validation. Use one discriminated `TypeAdapter` for one strict validation per decoded object and for schema generation in validation mode. [Python 3.11 JSON hooks](https://docs.python.org/3.11/library/json.html#json.loads), [Pydantic discriminated unions](https://docs.pydantic.dev/latest/concepts/unions/#discriminated-unions), [Pydantic TypeAdapter](https://docs.pydantic.dev/latest/api/type_adapter/)
4. **Existing files to modify.** After approval, modify only `src/moonlight/tool_turn.py` for decoder extraction and compatibility. Checklist and progress summary updates require separate approval after the completion report.
5. **New files.** Create only this understanding report now. After implementation approval, create `src/moonlight/decision_json.py`, `src/moonlight/agent_decision.py` and `tests/test_agent_decision.py`. Create the sibling `task_completed_summary.md` after evidence review or for a concrete blocker.
6. **Engineering practices.** Preserve duplicate-key rejection at every depth, rejection of nonstandard constants and overflowing floats, and the exact legacy callback and authorization order. Catch only `ValueError` and `RecursionError` around new decoding and validation. Document transport checks and whitespace-only rejection as runtime checks. The parser validates structure and confers no authority.
7. **Exclusions.** No untagged fallback in the new parser, automatic dispatch, registry lookup or tool-specific validation, second JSON decode, response repair, retries, routing, prompt or loop changes, provider integration, dependency changes, or Task 05 work.
8. **Tests and commands for Dan.** Write exactly 18 offline unittest methods V01–V18 with subtests for variants and `IsolatedAsyncioTestCase` for asynchronous cases. V01–V04 cover valid variants and preservation of data. V05–V14 cover discriminator, envelope, types, malformed documents, duplicate keys, numbers, size and sanitized errors. V15–V16 cover schema meaning and object independence. V17–V18 exercise the real bound turn for protocol separation, authorized success and revocation. Inspect decoder and adapter reuse, the narrow error boundary and absence of execution imports.

   Run from `/home/danish/projects/Multi-Agent-System/moonlight` in WSL with uv and the locked environment.

   ```bash
   uv run --locked python -m unittest discover -s tests -p 'test_agent_decision.py' -v
   echo $?
   uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
   echo $?
   ```

   Expect 18 focused and 178 total passing tests, both exiting `0` with no failures, errors or skips. Record HEAD and all four file fingerprints, and request actual counts, test IDs, warnings, exits and sanitized diagnostics. Check that legacy transport, cancellation, overlap and callback-guard regressions still pass.
9. **Expected results.** A–E require three exact typed variants, bounded and unambiguous decoding, schema fidelity and independence, protocol separation, and evidence of unchanged legacy behavior. A tagged reply cannot execute through `run_tool_turn`. The untagged legacy reply still succeeds for an advertised and authorized tool, and revocation still prevents handler entry.
10. **Checkout and concerns.** Local `HEAD` and `origin/main` match planning baseline `d08e29c05aa913b17534014953e7f57d996da968`. There were no staged or unstaged tracked changes, and the Task 04 contract was the only untracked file before this report. No applicable nested rulebook or competing decision parser was found. The project supports Python 3.11 or later and locks Pydantic 2.14.4 and pydantic-core 2.50.5. The Task 03 source and test fingerprints match its report, and its 160 passes are historical evidence.
11. **Proposed deviations.** None.

**Awaiting Dan’s approval to implement this task.**
