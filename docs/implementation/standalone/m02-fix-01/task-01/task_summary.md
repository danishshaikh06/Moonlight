# M02-FIX-01 · Task 01 · Understanding report

## 1. Task ID and objective

Standalone M02-FIX-01 Task 01, contract revision 2, closes three Module 02 gaps by independently checking the emitted plan, reconciling final reservation totals and bounding offline replies.

## 2. Observable functionality

The integration suite checks the full success graph. `demonstrate()` validates all 19 rows before returning them, and the CLI emits JSON only after validation and disclosure checks. Both commands apply the configured character allowance to every offline reply while preserving their public JSON and successful exit behavior.

## 3. Implementation approach and sequence

1. Document caller responsibility on `run_agent_loop`. Model admission charges the full output reserve before the responder runs. A live adapter must enforce the generation cap in provider tokens.
2. Bind both fixture responders to their execution context’s allowance through one private wrapper. Await the responder once, measure the original string with `len`, including whitespace, and raise a fixed error on overflow before the loop parses the reply.
3. Preserve request matching, trace checks and budget reconciliation. Have `_run_scenario` return its public row and private evidence containing the scenario, the positive input lengths matched to actual model entries and the configured allowance. Use only the matched prefix of counted requests. Build both collections in one `_collect_demonstration()` pass per invocation.
4. Have `demonstrate()` validate the rows and evidence together. Require one correctly ordered evidence entry per scenario, reject duplicates before indexing, and verify the expected number of model admissions from the scenario trace. With `I` equal to the sum of admitted input lengths and `R` equal to the allowance times their count, require `tokens == I + R` and `cost_units == I + 2 * R`. Retain existing row checks and keep serialization, disclosure checks and printing in `main` after validation.
5. Add the three integration methods, extend T12-09 at the collector boundary, and review the diff for Dan’s test handoff.

## 4. Existing files to modify after implementation approval

- `src/moonlight/runtime/agent_loop.py` for the `run_agent_loop` docstring only.
- `examples/module_02_agent.py` for the shared reply guard, evidence collection and final validation.
- `tests/integration/test_module_02_agent.py` for F1–F3 and the T12-09 extension.

## 5. New files

- `docs/implementation/standalone/m02-fix-01/task-01/task_summary.md` for this approval gate.
- `docs/implementation/standalone/m02-fix-01/task-01/task_completed_summary.md` at the reporting stage, after review of Dan’s evidence or when reporting a blocker.
- `docs/implementation/standalone/m02-fix-01/checklist_completion_summary.md` at the documentation stage, after planner review, Dan’s acceptance and separate authorization to update both standalone records.
- New implementation files. None.

## 6. Engineering practices

Reuse the real parser, loop, and existing `unittest` and CLI assertions. Keep evidence typed and local to each collection, preserve fixed diagnostics, and preserve authorization, project isolation, admission denial precedence and cancellation propagation.

## 7. Exclusions and mistakes to avoid

Keep graph expectations independent of `_PLAN`, verifier output and observed order. Exclude tool admissions and counted requests denied before model entry from the reservation calculation. Avoid row- or snapshot-derived expectations, historical totals, repeated executions for evidence and global caching. Preserve original replies at or below the bound. Reply truncation, reserve changes, refunds, retries, public interface changes, dependency and CI changes, Module 02 record edits and live provider calls are outside scope.

## 8. Tests and commands for Dan

- **F1.** Parse the actual success reply unchanged with `parse_execution_plan`. Compare the complete mapping against test literals. `design` has no prerequisites, `api` and `ui` each require `design`, and `review` requires both `api` and `ui`. Either missing review edge fails equality even when order stays the same.
- **F2.** Use the real collector and independently recompute both public totals for all 19 scenarios with fixture rates 1 and 2. Expect six admitted input lengths for `success`, zero for `oversized`, `tokens` and `cost`, and one for `duration` even though its second request was counted. Confirm the public rows contain only the existing keys.
- **T12-09.** Collect real rows and evidence once and feed fresh copies through the patched private collector into `main(["demonstrate"])`. Preserve the unchanged, missing-row, wrong-count and wrong-write cases. Add joint success-total corruption, missing evidence and a changed admitted input length. Expect exact public rows and empty stderr for the unchanged case. Every corruption exits 1 with empty stdout and exactly `Demonstration failed.\n` on stderr. Retain the disclosure assertions.
- **F3.** Run the shared wrapper through the real loop with a valid short plan and a fresh execution per case. Confirm both blocked replies parse in isolation. Use a nondefault allowance that fits the plan and pad the blocked reply with JSON whitespace to the exact bound or one character over. Expect `blocked/model_blocked` and `failed/model_failed`, respectively, with two full model reservations at fixture rates, zero completed steps, no tool activity or retries, and no disclosed reply. Inspect both fixture bindings.

Dan runs these from the repository root with Bash and uv 0.14.0. `check.sh` prepares the locked environment with Python 3.11.18.

```bash
./scripts/check.sh
printf 'full exit %s\n' "$?"
uv run --no-sync python -m unittest -v tests.integration.test_module_02_agent
printf 'focused exit %s\n' "$?"
uv run --no-sync python examples/module_02_agent.py checkpoint
printf 'checkpoint exit %s\n' "$?"
uv run --no-sync python examples/module_02_agent.py demonstrate
printf 'demonstration exit %s\n' "$?"
```

Expect four zero exits, successful setup and four passing check phases, 306 full and 14 focused methods, and zero failures, errors, skips or unexpected outcomes. Keep D04, L10-11 and T12-01–10. Checkpoint retains two ordered records, four model calls, two handlers and six admissions. Demonstration retains 19 ordered rows, including four verified writes, six model calls and ten admissions for `success`. Both commands should have empty stderr. Record the tested revision and matching diff, phase results, counts, exits, warnings, outputs and sanitized diagnostics. Existing regressions cover authorization and cancellation. Provider generation and billing are outside this offline evidence.

## 9. Expected acceptance results

- **A** is supported by exact equality against the independently specified graph.
- **B** is supported by same-run admission evidence for every scenario and rejection of coordinated row corruption or inconsistent evidence before any stdout is written.
- **C** is supported by exact-fit and overflow outcomes with retained charges, both guarded fixture bindings, and a docstring-only runtime diff.
- **D** requires Dan’s successful full and focused checks and both command results on the reviewed diff.

## 10. Checkout, risks and open points

Branch `main` tracks `origin/main` at `8059586e6b38720303c87c9dca8624e978a349c3`. The index and tracked working tree were clean before this report. The only pre-existing uncommitted paths were the untracked `docs/implementation/standalone/m02-fix-01/checklist.md` and `docs/implementation/standalone/m02-fix-01/task-01/task.md`. Source, examples, tests, scripts and checked tool configuration match `494f033`. No applicable nested `AGENTS.md` was found.

The locked checklist records the earlier pending contract decision. Revision 2 records Dan’s subsequent approval and still requires a separate implementation decision. No blocking ambiguity found. The output guard uses returned fixture characters, so it cannot establish live provider token usage or billing. The pins in `.python-version`, `pyproject.toml` and `uv.lock` agree with the contract. Installed versions and test results are unverified at this stage.

## 11. Proposed deviations

None.

**Awaiting Dan’s approval to implement this task.**
