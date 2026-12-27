# Moonlight Module 01 Task 04 understanding report

1. **Task ID and objective.** Module 01, Task 04 of 08 adds one internal async dispatch boundary that turns a decoded tool proposal into typed input for a trusted handler.
2. **Observable functionality.** `moonlight.tool_dispatcher.dispatch_tool` accepts a tool name, decoded arguments and a keyword-only handler mapping supplied by trusted application code. It awaits only the exact registered tool’s handler, once, with the validated model as its sole positional argument. The caller receives the handler’s original dictionary, including an empty one. Lookup, validation, handler failures and cancellation reach the internal caller.
3. **Implementation approach.** After separate approval, recheck the checkout and use the specified `_ToolHandler = Callable[[BaseModel], Awaitable[dict[str, Any]]]` and coroutine signature. Check the exact built-in `str` type, index `TOOL_REGISTRY`, check the exact built-in `dict` type, and call the registered model’s `model_validate` once. Only then look up the same name in `handlers` with `get`, reject a missing or non-callable binding with the fixed `RuntimeError`, and directly return the awaited result. Preserve the fixed type-error messages and allow the first failing stage to surface unchanged.
4. **Existing files to modify or delete.** None.
5. **New files.** Create `docs/implementation/module-01/task-04/task_summary.md` now. After implementation approval, create `src/moonlight/tool_dispatcher.py` and `tests/test_tool_dispatcher.py`. Write `docs/implementation/module-01/task-04/task_completed_summary.md` after reviewing Dan’s evidence or when documenting a blocker under the contract.
6. **Engineering practices.** Keep dependencies one-way from dispatcher to registry to schemas. Keep bindings local to each invocation and preserve structured errors without logging raw data. Document the trust boundary in the docstring and test with the real registry, validator and async test-local handlers.
7. **Exclusions.** Keep the dispatcher disconnected from live tools because application authorization, safe caller-facing errors and production service ownership are pending. This task adds no operational binding, authorization logic, JSON parsing, schema generation, provider SDK, retry, synchronous adapter, route, CLI entry point or persistence.
8. **Planned tests and commands for Dan.** Write one `IsolatedAsyncioTestCase` method per ID, using fresh fixtures and subtests. D01–D02 check exact routing, one typed invocation, text preservation and result identity. D03–D07 cover missing fields, lengths, blank text, strict types and forged control fields. D08–D11 check exact containers and names, registry precedence and invalid bindings. Assert zero handler calls on every rejection before invocation. D12 checks exception identity without retry. D13–D14 use events, bounded waits and cleanup to test cancellation and independent concurrent bindings. D15 checks the required keyword-only binding argument. Dan runs both commands in the repository root in WSL with the locked Python 3.11 environment.

   ```bash
   uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
   echo $?
   uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
   echo $?
   ```

   Expect 15 focused and 48 total tests, both with exit code zero and no failures, errors, required skips, unawaited coroutine warnings or leaked tasks. Record Python version, commands, status codes, counts, sanitized failures and the revision plus working diff or file blob IDs.
9. **Expected results.** The dispatcher follows the contract’s check order, passes one typed object to the exact binding and preserves result identity. Rejections before invocation leave handlers untouched. Handler exceptions and cancellation propagate, and overlapping calls keep their bindings independent. Completion requires both reports, recorded implementation approval and Dan’s successful results for D01–D15 and the 33 regression tests.
10. **Checkout and technical concerns.** HEAD and the local `origin/main` reference match `0843d4a0d385d73bb50efdc9bb0b31336aff7443`. There are no tracked changes. The Task 04 contract was the only untracked file before this report. No applicable nested rulebook, dispatcher or operational handler was found. The Task 03 registry and test file match the reviewed blob IDs in its completion report. The checkout uses Python 3.11, Pydantic 2.14.4 and pydantic-core 2.50.5. Bindings must stay stable for the duration of a call. One await per call does not prevent duplicate requests.
11. **Proposed deviations.** None.

**Awaiting Dan’s approval to implement this task.**
