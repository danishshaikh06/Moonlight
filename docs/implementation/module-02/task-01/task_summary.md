# Moonlight Module 02 Task 01 understanding report

1. **Task ID and objective.** Module 02 Task 01 gives trusted application code a stable way to select a registered agent’s role, responsibility and system prompt together. The agent ID identifies a reusable definition, the role labels the worker in the model request, and a future run ID identifies an individual execution.
2. **Observable functionality.** `AGENT_REGISTRY` exposes exactly `planning.planner` and `quality.reviewer`, with the exact roles, responsibilities and prompts in Section 11. `resolve_agent` returns the stored instance by identity for an exact ID. The definition contains only the four required string fields.
3. **Implementation approach.** After separate approval and a checkout recheck, define a frozen, keyword-only `AgentDefinition` with generated repr disabled. Check all field types before content, share the opaque ID content rule between construction and resolution, and initialize the mapping once with `_build_registry`. The builder checks duplicates before insertion and returns a `MappingProxyType` over its private dictionary. The resolver validates before one direct lookup. [Python 3.11 dataclasses](https://docs.python.org/3.11/library/dataclasses.html#dataclasses.dataclass), [Python 3.11 mapping proxy](https://docs.python.org/3.11/library/types.html#types.MappingProxyType)
4. **Existing files to modify.** None during implementation. The Module 02 checklist and its existing progress summary are eligible for updates only after the completion report and Dan’s separate documentation approval.
5. **New files.** This understanding report is the only file created now. After implementation approval, create `src/moonlight/agent_registry.py` and `tests/test_agent_registry.py`. Create `task_completed_summary.md` after reviewing evidence or to document a concrete blocker.
6. **Engineering practices.** Require exact built-in strings before string operations, reject IDs with any character that passes `isspace()`, and preserve accepted text verbatim. Use the prescribed construction and lookup errors and suppress the underlying lookup exception on a miss. Lookup selects static metadata and grants no authority. Use standard-library imports in the new production module.
7. **Exclusions.** No normalization, aliases, fallback, dynamic registration, policy, execution state, run IDs, model calls, production context wiring, package-root export, dependency changes or Task 02 work. Preserve existing code, tests and user changes.
8. **Tests and commands for Dan.** Write exactly 12 offline unittest methods. A01–A05 check literal seed values, identity, unknown IDs, invalid types and whitespace. A06–A11 check constructor binding, validation order, verbatim text, frozen fields, mapping mutation and duplicate rejection. A12 uses the real `AgentContext` and `build_model_request` for both definitions with empty grants. Use subtests for variants, check exact explicit exception types and arguments, and verify that failed operations preserve the original keys and instances. Inspect direct lookup and private backing storage by hand.

   Run from `/home/danish/projects/Multi-Agent-System/moonlight` in WSL with uv and the locked environment.

   ```bash
   uv run --locked python -m unittest discover -s tests -p 'test_agent_registry.py' -v
   echo $?
   uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
   echo $?
   ```

   Expect 12 focused and 130 total passing tests, each run exiting `0` with no failures, errors or skips. Record reviewed revision and file fingerprints and request the actual test IDs, counts, warnings, exit codes and sanitized failures.
9. **Expected results.** A–D require exact and repeatable resolution, immutable definitions and duplicate-safe registration, and compatibility with the existing request builder without implicit grants. The integration request carries the selected prompt and role and the original task content. It omits identity, responsibility and policy fields and has an empty tool list. Regression evidence comes from Dan’s full run.
10. **Checkout and concerns.** Local `HEAD` and `origin/main` match planning baseline `b05afc4145ead80d6d6c8838d004035671982718`. No staged or unstaged tracked changes were present. The pre-existing untracked files are `docs/architecture/module-02.png`, the Module 02 checklist, its empty `checklist_completion_summary.md`, and this task’s contract. No applicable nested instructions or competing identity registry were found. The locked checklist records Module 01 progression approval and cites 118 historical passing tests. The project supports Python 3.11 or later and locks Pydantic 2.14.4 and pydantic-core 2.50.5.
11. **Proposed deviations.** None.

**Awaiting Dan’s approval to implement this task.**
