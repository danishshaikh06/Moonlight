# Moonlight Module 01 Task 05 understanding report

1. **Task ID and objective.** Module 01, Task 05 of 08 makes the dispatcher enforce the registry’s required permission before validating arguments or reading a handler binding.
2. **Observable functionality.** Every call must supply a keyword-only `granted_permissions: frozenset[str]` snapshot from trusted application code. Only the exact, case-sensitive grant authorizes the registered tool. Authorized calls retain the existing typed handler input, single await, result identity and error propagation.
3. **Implementation approach.** After separate approval, recheck the checkout and update the signature and docstring. Preserve exact name validation and indexed registry lookup. Validate the built-in `frozenset` and its members in at most one pass, then check the registry requirement using the same plain, nonempty, trim-stable string rule. Use one exact membership check before touching arguments or bindings. Preserve the contract’s fixed errors `Invalid granted permissions`, `Invalid tool permission configuration` and `Tool permission denied`. [Python 3.11 set types](https://docs.python.org/3.11/library/stdtypes.html#set-types-set-frozenset)
4. **Existing files to modify.** After implementation approval, edit `src/moonlight/tool_dispatcher.py` to enforce the permission and `tests/test_tool_dispatcher.py` to migrate D01–D15 and add P01–P12.
5. **New files.** Create `docs/implementation/module-01/task-05/task_summary.md` during the understanding stage and its sibling `task_completed_summary.md` at evidence review or when documenting a blocker. No deletions.
6. **Engineering practices.** Keep the registry as the source of requirements and application wiring as the source of grants. Treat grants and bindings as per-call inputs. Keep the existing dependency direction, preserve exception precedence and omit payloads, tool names, grant names and identities from the new errors.
7. **Exclusions.** No default or inferred grants, matching by wildcard, prefix or role, cached authorization, authentication, resource policy, live handlers, transport error conversion, new dependencies, or changes to the registry, schema, CLI or earlier reports.
8. **Tests and commands for Dan.** Migrate D01–D15 with explicit immutable test grants. Supply valid grants in both D15 subtests so that omitting or passing `handlers` positionally remains the sole binding error. Add exactly twelve async methods. P01–P04 cover exact grants, denials, implied privileges and keyword binding. P05–P06 cover malformed containers and members. P07–P10 cover rejection precedence, forged fields and registry-owned requirements. P11–P12 cover error disclosure and sequential and overlapping calls. Assert zero handler calls on every rejection. Run both commands from the Moonlight repository root in WSL with uv and the locked Python environment.

   ```bash
   uv run --locked python -m unittest discover -s tests -p 'test_tool_dispatcher.py' -v
   echo $?
   uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
   echo $?
   ```

   Expect 27 focused and 60 total passing, exit code zero for both, and no failures, errors or skips. Record the reviewed revision and file fingerprints, commands, counts, exit codes and sanitized failures.
9. **Expected results.** Permission enforcement follows the prescribed order, uses the registry requirement and leaves unauthorized handlers untouched. Authorized calls preserve Task 04 behavior. Completion requires source review, both reports, recorded implementation approval and Dan’s matching test evidence.
10. **Checkout and technical concerns.** HEAD and local `origin/main` match `968ffe881b4d8ca39a6c17b0bd04148224d7d88f`. There were no staged or unstaged tracked changes, and the Task 05 contract was the only untracked file before this report. No applicable nested rulebook or separate module checklist was found. Dispatcher references in source and tests are limited to its definition and offline test calls. No operational callers, aliases or wrappers were found. The dispatcher and test blob IDs match the Task 04 completion report. The project targets Python 3.11 and locks Pydantic 2.14.4 and pydantic-core 2.50.5. This interface intentionally requires callers to supply grants, and a newer snapshot affects subsequent calls.
11. **Proposed deviations.** None from the task contract. Dan approved the P10-only exception to the root mocking rule. P10 will temporarily rebind only the dispatcher’s registry reference to an isolated mapping, restore it on exit and verify the original registry is intact.

**Awaiting Dan’s approval to implement this task.**
