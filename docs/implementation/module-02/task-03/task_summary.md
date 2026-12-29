# Moonlight Module 02 Task 03 understanding report

1. **Task ID and objective.** Module 02 Task 03 binds a trusted run ID, registered agent, scoped task, per-request token limits and current permission reader into one immutable execution context for a single existing offline tool turn.
2. **Observable functionality.** `AgentExecutionContext` derives an exact `AgentContext` using the registered ID, role and prompt, and preserves the supplied task data. `get_grants()` reads once using positional IDs in the order run, project, task and agent, then computes effective permissions from the current snapshot. `run_turn()` delegates to the existing turn and returns its serialized outcome. Construction makes no callback calls.
3. **Implementation approach.** After explicit approval and a checkout recheck, extract `validate_token_budget` and call it at the original guard position in `build_model_request`, leaving count and overflow checks in the builder. Use a frozen, keyword-only dataclass with generated repr disabled, required `InitVar` inputs for agent and task data, and one derived `context` field with `init=False`. Validate run ID, resolve agent, construct `AgentContext`, validate limits and check reader callability in that order. Implement fresh grant reads with `get_effective_permissions` and await `run_tool_turn` once with the bound context, reader, stored limits and caller callbacks. [Python 3.11 dataclasses](https://docs.python.org/3.11/library/dataclasses.html#init-only-variables)
4. **Existing files to modify.** After approval, modify only `src/moonlight/model_request.py` to share token-limit validation. Updates to the two Module 02 checklist records require separate approval after the completion report.
5. **New files.** Create only this understanding report now. After approval, create `src/moonlight/execution_context.py` and `tests/test_execution_context.py`. Create the sibling `task_completed_summary.md` after evidence review or for a documented blocker.
6. **Engineering practices.** Keep dependencies one-way and reuse validation, effective permission calculation and dispatch. Store only the run ID, derived context, two limits and reader. Keep lookup errors and callback exceptions intact, omit internal binding data from model requests, and preserve cancellation. The trusted application owns caller authentication, scope ownership, run ID uniqueness and the current assignment snapshot.
7. **Exclusions.** No caller context, role, prompt, grant or limit overrides, cached snapshots, production handlers, ID generation, persistence, iteration, cumulative budgets, package exports, dependency changes or Task 04 work. Preserve existing tests and application callers.
8. **Tests and commands for Dan.** Write exactly 16 offline unittest methods X01–X16 with subtests for variants and `IsolatedAsyncioTestCase` for async cases. X01–X05 cover construction, immutability, binding and failure order. X06–X08 cover shared limits, scoped reads and initial reader failures. X09–X13 cover budget boundaries, typed success, revocation, hidden tools and refresh failures through the real turn. X14–X16 cover four-ID isolation, overlapping turns with bounded events and cleanup, cancellation and callback guards. Inspect single delegation, grant refresh, lack of snapshot storage and unchanged builder guard order.

   Run from `/home/danish/projects/Multi-Agent-System/moonlight` in WSL using uv and the locked environment.

   ```bash
   uv run --locked python -m unittest discover -s tests -p 'test_execution_context.py' -v
   echo $?
   uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
   echo $?
   ```

   Expect 16 focused and 160 total passing tests, both exiting `0` with no failures, errors or skips. Record HEAD, all three file fingerprints, actual IDs, counts, warnings, exit codes and sanitized diagnostics. Confirm the full run includes the prior 144 cases, including M09–M12, U16–U17 and G10–G14.
9. **Expected results.** A–E require an immutable run binding, shared strict limits and validated scoped reads, unchanged turn behavior, independent interleaved and overlapping runs, and matching focused and regression evidence. Revocation before dispatch prevents a handler call. A later grant leaves a tool hidden from the original offer unavailable. A successful authorized turn returns the existing status-only JSON.
10. **Checkout and concerns.** Local `HEAD` and `origin/main` match the planning baseline `00d5bb46015957d19e0dc47e84b8fa5fcbd4babf`. There were no staged or unstaged tracked changes, and the Task 03 contract was the only untracked file before this report. No applicable nested rulebook or competing execution context was found. The Task 02 implementation and test fingerprints match its completion report, and its 144 passes are historical evidence. The checklist now shows Task 01 approved, while the progress summary says the earlier pending entry remains. Section 18 reserves the additive clarification and verification of explicit Task 02 acceptance for the post-report documentation stage.
11. **Proposed deviations.** None.

**Awaiting Dan’s approval to implement this task.**
