# Moonlight Module 01 Task 07 understanding report

1. **Task ID and objective.** Module 01, Task 07 of 08 adds a synchronous formatter for a completed tool dispatch so a future consumer can see the outcome while handler data stays internal.
2. **Observable functionality.** `serialize_tool_result(outcome: ToolCallResult) -> str` emits exactly `{"ok":true}` for success and the contract’s compact JSON line for each canonical failure. Malformed envelopes raise `ValueError("Invalid tool result")`. A legitimate `TOOL_FAILED` envelope remains data. A formatter rejection signals an internal contract violation after dispatch and gives no evidence about execution, persistence or retry safety.
3. **Implementation approach.** After separate approval, recheck the checkout and add the formatter after `dispatch_tool_result`. On the outer envelope and nested error, check exact built-in dictionary type and length, then exact built-in string keys before keyed lookup. Check the Boolean discriminator by identity and explicitly require the matching branch key. For success inspect only the payload’s type and build a status-only dictionary. For failure verify exact string values, match the canonical code and message in `_ERROR_MESSAGES`, then rebuild with `_failure`. Encode only the newly constructed dictionary once with compact separators, `ensure_ascii=True` and `allow_nan=False`. [Python 3.11 JSON encoding](https://docs.python.org/3.11/library/json.html#json.dumps)
4. **Existing files to modify.** After implementation approval, edit `src/moonlight/tool_dispatcher.py` for the formatter and its docstring and `tests/test_tool_dispatcher.py` for J01–J12.
5. **New files.** Create `docs/implementation/module-01/task-07/task_summary.md` at the understanding stage and its sibling `task_completed_summary.md` at evidence review or when documenting a blocker. No deletions.
6. **Engineering practices.** Keep formatting separate from execution. The formatter accepts a completed envelope without access to handler bindings, grants or a dispatch call. Keep success data opaque and preserve the original envelope and payload by identity and content. Reuse the trusted error definitions and keep unexpected encoder failures visible to the caller.
7. **Exclusions.** No payload traversal, copying, field disclosure, coercion, logging, redispatch, retry, provider connection, operational task creation, dependency changes or changes to the existing dispatch APIs, registry, schemas, CLI or prior tests and reports.
8. **Tests and commands for Dan.** Add exactly twelve methods without changing prior assertions. J01–J04 check the canonical strings and opaque private or non-JSON payloads. J05–J08 exercise malformed envelopes, exact types and invalid failure pairs. J09 checks repeatability and immutability with a large payload. Async J10–J12 exercise real dispatch, result identity, authorization, execution failure and invocation counts. Compare valid outputs to independent literal strings and decoded objects, and assert the exact exception type and arguments for invalid inputs. Run both commands from the repository root in WSL with uv and the locked Python environment.

   ```bash
   uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
   echo $?
   uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
   echo $?
   ```

   Expect 53 focused and 86 total passing, with both exit codes zero and no failures, errors or skips. Record reviewed revision and file fingerprints, test IDs and counts, exit codes and sanitized failure details.
9. **Expected results.** Valid envelopes produce only the four canonical strings. Successful handler fields stay private, malformed envelopes raise the fixed local error, and repeated formatting leaves dispatch behavior and invocation counts intact. Completion requires both reports, separate implementation approval and Dan’s passing evidence matching the reviewed files.
10. **Checkout and technical concerns.** Local HEAD and `origin/main` match `2065fa0cc5a9e50903786fc6eb5328474850d078`, ahead of the planning baseline `5667529` with documentation changes, including the current rulebook, checklist documents and Task 07 contract. The working tree was clean before this report. The dispatcher and test blob IDs match Task 06’s completion report. No applicable nested rulebook, competing serializer, operational caller or approved handler-output schema was found. The project targets Python 3.11 and locks Pydantic 2.14.4 and pydantic-core 2.50.5. Status-only success supplies no identifier for a follow-up operation, and the formatter assumes trusted internal wiring.
11. **Proposed deviations.** None.

**Awaiting Dan’s approval to implement this task.**
