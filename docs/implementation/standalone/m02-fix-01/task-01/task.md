# M02-FIX-01 · Verify the plan, reconcile reservations and bound offline replies

## 1. Task overview

**Standalone Task 01 · Contract revision 2 · Approved by Dan.** [Locked checklist revision 1](../checklist.md) combines F1, F2 and F3 in one task. Dan withdrew the F1-only revision 1 and approved this combined scope on 1 January 2027. No implementation is authorized. Module 02 retains its 12 accepted tasks.

Inspected local `main` at `8059586e6b38720303c87c9dca8624e978a349c3`. Source, examples, tests and scripts match the reviewed `494f033` baseline. Both standalone planning files are local and untracked. Reuse Module 02 Tasks 05–06, 09 and 10–12.

## 2. Objective and purpose

The example shares one graph between generation and verification. It checks budget totals before building each row, but the final validator accepts matching changes to both totals. The loop reserves output without measuring what a responder returns. Use the real plan parser, admitted request counts and configured allowance to close all three gaps together. Dan and the integration suite consume the validated report and regression evidence.

## 3. Scope of implementation

Change the example, the loop interface documentation and the integration tests listed in section 8. Preserve runtime behavior, public interfaces, both commands and all 19 scenarios. Work on this task alone. No changes to Module 02 records, dependencies, CI or budget policy.

## 4. What to do

- **F1** — Assert every direct prerequisite in the successful planning reply against a test-owned graph.
- **F2** — Validate both final reservation totals against independent, scenario-specific counts before emitting any output.
- **F3** — Explain the responder’s responsibility and enforce the configured character allowance on every offline reply in both commands. Exercise exact fit and overflow through the real loop.

## 5. How to do it

1. **Wait for Dan to approve revision 2.** Inspect section 7, the locked checklist and working tree. Write only `task_summary.md` per `AGENTS.md` §3. **End the turn and wait for Dan’s separate implementation approval** against that summary.
2. Recheck the diff after approval. In the `run_agent_loop` docstring explain that callers bind the responder to the execution’s output allowance in compatible units. The loop charges reservations at admission. A live adapter must enforce a generation cap using provider tokens.
3. In the example, share one private responder wrapper between `checkpoint` and `_run_scenario`. Bind `execution.reserved_output_tokens` from the corresponding context. Await the original responder once and check the complete returned string before returning it to the loop. Cover every branch, including planning, tool, malformed, blocked and final replies.
4. Keep the counted-versus-delivered checks, trace checks and budget reconciliation. In `_run_scenario` retain the matched input lengths for actual model entries only. Return the public row alongside private evidence from the same execution. Exclude trailing counted requests that never reached the responder.
5. Extract the existing scenario collection into private async `_collect_demonstration`. Collect the rows and evidence together once per invocation. Have `demonstrate()` call `_validate_report` with both before returning just the rows. In `main` keep serialization, disclosure checks and printing after validation. Remove the redundant rows-only validation call.
6. In `_validate_report` preserve existing checks. Require one matching evidence entry per scenario, expected model count and the two independent equalities in section 11. Reject missing, extra or misaligned evidence. Keep evidence local to this invocation.
7. Add the three test methods and extend T12-09 per section 15. Inspect the diff, give Dan the commands and stop for his evidence.

## 6. What NOT to do

Never source graph expectations from `_PLAN`, observed order or verifier output. Never infer expected totals from a row or budget snapshot, hard-code historical totals, rerun scenarios for evidence, or cache counts globally. Do not truncate replies, count re-encoded JSON, increase the reserve, refund charges, add retries or change provider interfaces. Preserve all earlier assertions.

## 7. Existing files and components to inspect

Treat these files as read-only except for the exact edits in section 8.

| Path | Reason |
|---|---|
| `AGENTS.md` | Approval gates, report formats and evidence rules |
| `docs/implementation/module-02/known-issues.md` and `docs/implementation/module-02/verification_report.md` | F1–F3 scenarios and verification limits |
| `docs/implementation/module-02/capability_target.md`, `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md` | Approved join and accepted baseline |
| `docs/implementation/module-02/task-12/task.md` §11 and `docs/implementation/module-02/task-12/task_completed_summary.md` | Independent graph specification and prior regression evidence |
| `docs/implementation/module-02/task-09/task.md` §19 and `docs/implementation/module-02/task-09/task_completed_summary.md` | Reservation assumptions and admission evidence |
| `src/moonlight/runtime/agent_loop.py` and `src/moonlight/runtime/execution_budget.py` | `ask_model`, `admit_model`, failure mapping and permanent charges |
| `examples/module_02_agent.py` | Trace the responder to `_plan_reply` and the shared `_PLAN` used by `verify_effect`. Follow both responder bindings and the path from `count_tokens` to `_validate_report` |
| `src/moonlight/protocol/execution_plan.py` | Parser, strict step fields and graph validation |
| `tests/runtime/test_dependency_evaluation.py` and `tests/integration/test_module_02_agent.py` | D04 checks readiness. T12-01 checks observed success. Neither independently checks the emitted graph |
| `.python-version`, `pyproject.toml`, `uv.lock`, `scripts/run_tests.py`, `scripts/check.sh` and `.github/workflows/ci.yml` | Pins, discovery and required checks |

## 8. Files expected to be created or modified

Repository root `/home/danish/projects/Multi-Agent-System/moonlight`. All directories below already exist. Reuse them. Paths are repository-relative. Steps 3–5 require separate implementation approval.

| Order and path | Action, owner and timing | Responsibility and evidence |
|---|---|---|
| 1 · `docs/implementation/standalone/m02-fix-01/task-01/task.md` | Planner revises for Dan’s contract review | Maps the locked checklist to one assignment |
| 2 · `docs/implementation/standalone/m02-fix-01/task-01/task_summary.md` | Coding agent creates after contract approval | Reconciles checkout and contract for Dan’s implementation decision |
| 3 · `src/moonlight/runtime/agent_loop.py` | Coding agent modifies docstring only | Explain `run_agent_loop` obligations to callers. Inspect diff and verify F3 |
| 4 · `examples/module_02_agent.py` | Coding agent modifies | Section 5 wrapper and collection feed the loop and report validator. Verify through section 15 integration tests and both commands |
| 5 · `tests/integration/test_module_02_agent.py` | Coding agent modifies | Add F1, F2 and F3 methods, extend `Module02DemonstrationTests` T12-09. Dan verifies by discovery |
| 6 · `docs/implementation/standalone/m02-fix-01/task-01/task_completed_summary.md` | Coding agent creates at reporting stage | Maps diff and Dan’s evidence to criteria for independent review |
| 7 · `docs/implementation/standalone/m02-fix-01/checklist.md` | Coding agent updates only after section 18 gates | Preserve lock and decisions, record verified outcome for planner review |
| 8 · `docs/implementation/standalone/m02-fix-01/checklist_completion_summary.md` | Coding agent creates under the same authorization | Consolidate evidence, acceptance and limitations for planner closeout |

No new directories, deletions, moves, renames or placeholders. Apply `AGENTS.md` §12 only for a qualifying failure.

## 9. Architectural requirements

The test owns graph expectations. The example owns fixture units, evidence collection and validation. The loop continues to trust the application-bound responder and the budget continues to reserve in advance. Separating collection from validation allows T12-09 to alter a row after reconciliation while leaving the original counts and real validator intact. Tests may import the example, protocol and runtime. Keep production code independent of tests and examples.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

Apply `AGENTS.md` §§4–6 and 11. Keep the changes local, typed and deterministic. Preserve the existing unittest conventions and avoid suppression comments.

## 11. Required inputs and outputs

`_plan_reply(scenario: str) -> str` supplies JSON for `success`. `parse_execution_plan(response: str) -> ExecutionPlan` validates the sole top-level field `steps`. Each step has `step_id: str`, nonblank `instruction: str` and `depends_on` as a JSON array decoded to a tuple of strings. Compare exactly these IDs and direct prerequisites.

| ID | Direct prerequisites |
|---|---|
| design | Empty set |
| api | design |
| ui | design |
| review | api and ui |

**F2.** Keep `demonstrate() -> list[DemonstrationRow]` asynchronous. Retain exactly the existing row keys and order of scenarios. Private evidence associates each scenario with a tuple of positive integer input lengths and its configured output allowance. An empty tuple represents zero model calls. Reject duplicate scenario associations before a mapping could overwrite them. Let I be the sum of lengths and R the allowance multiplied by their count. At fixture rates 1 and 2, require `tokens == I + R` and `cost_units == I + 2 * R`. Count neither tool admissions nor denied model attempts in R.

**F3.** Preserve `respond: Callable[[ModelRequest], Awaitable[str]]`. Measure the original reply in Python characters including whitespace. Return it unchanged at or below the bound. Both fixtures currently reserve 512. The public checkpoint and demonstration JSON gain no fields.

## 12. Dependencies and integration requirements

Use repository-managed Python 3.11.18 and uv 0.14.0. The lock resolves Pydantic 2.14.4 within the declared 2.x range, Ruff 0.17.8 and basedpyright 1.40.3. These are repository pins, not verified local installations. Existing unittest discovery covers the file. No dependency, configuration, migration, database, service or deployment changes. Dan controls any rollback of the changes.

## 13. Error handling requirements

F1 parser failures propagate to unittest before graph comparison. F2 mismatches raise a fixed, safe error before serialization. Retain the CLI failure behavior in section 15. F3 overflow raises an ordinary exception with a fixed message inside the responder boundary. Existing loop handling returns `failed/model_failed` before parsing, with prior charges and effects intact. No further calls, retries or replay. Preserve cancellation propagation and admission denial precedence.

## 14. Security requirements

Use synthetic offline fixtures only. Never print private counts, raw requests, replies, approved facts, private markers or exception details. Keep existing public totals and stream checks. Preserve grant checks and project isolation. No credentials, external services or live writes.

## 15. Testing instructions

The coding agent adds three unittest methods, one per F1, F2 and F3, and extends T12-09 in place. Use subtests for grouped cases. **Dan alone executes all checks.** Use the repository root, Bash and uv 0.14.0. The first command prepares the locked environment.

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

| ID | Setup and steps | Required result | Criterion |
|---|---|---|---|
| F1 | Pass the actual `_plan_reply("success")` unchanged to `parse_execution_plan`. Compare every step ID and its prerequisite set with literal section 11 expectations. | Exact mapping, including empty design dependencies. No tools or writes. Inspect that removing either review edge breaks equality even with unchanged order. No source mutation required. | A |
| F2 | Use the real collector. Check the evidence against the public totals independently with fixture rates for all 19 scenarios. Inspect `success`, `oversized`, `tokens`, `cost` and `duration` in particular. | Six admitted inputs for success, zero for the next three and one for duration despite its second count. Empty evidence tuples give zero totals. No evidence appears in public rows. | B |
| T12-09 | Collect real rows and evidence once. Supply fresh copies per subtest at the private collector boundary through `main(["demonstrate"])`. Preserve unchanged, missing row, wrong count and wrong write cases. Separately increment both success totals by one with evidence untouched, remove one evidence entry, and change one admitted input length with rows untouched. | Unchanged returns 0 with exact public rows and empty stderr. Every corruption returns 1, empty stdout and only `Demonstration failed.` followed by a newline on stderr. Keep disclosure assertions. Never patch validation or `demonstrate` itself. | B |
| F3 | Use the shared offline wrapper with real `run_agent_loop`, fresh execution per case and a valid short plan. Return a valid blocked decision padded with JSON whitespace to exactly the configured allowance, then one character over in a separate run. Verify both strings parse in isolation. Use a nondefault reserve large enough for the plan to expose a fixed 512 check. | Exact fit yields `blocked/model_blocked`. Overflow yields `failed/model_failed`. Both retain exactly two model admissions and their full input and output reservations at fixture rates, no completed steps, handlers, verifiers, retries or disclosed reply. Inspect both example call sites for wrapper use. | C |
| R1 | Run full and focused commands on the same diff. Retain D04, L10-11 and T12-01–10, including cancellation and repeatability. | Setup and four phases pass. Expect 303 prior methods plus three new ones, 306 full and 14 focused. | D |
| R2 | Run checkpoint and demonstrate in separate processes. Compare stdout with existing command assertions. | Two checkpoint records in requirements then verification order, four model calls, two handlers and six admissions. All 19 demonstration rows in order, four verified success writes, six success model calls and ten admissions. Empty stderr. | D |

Expect four exits of 0. Request Dan’s tested revision and matching diff, phase outcomes, discovered/run/pass/fail/error/skip counts, warnings, exits, command outputs and sanitized diagnostics. Require no failures, errors, skips, discovery errors or unexpected outcomes. Investigate count differences. Keep inspection separate from execution and obtain fresh evidence after edits. Existing regressions cover authorization and cancellation. No new database, concurrency or live-provider paths are introduced. **Awaiting Dan’s test results**.

## 16. Expected results and gains

The suite detects dependency drift even when order stays stable. The CLI refuses inconsistent accounting before publishing a report. Offline replies respect the configured fixture limit. Later workflows can reuse this evidence for planning and admission behavior. Actual billing and implementation of the authentication feature remain outside the demonstration.

## 17. Acceptance criteria

- **A · F1** — Independent exact graph equality passes. Inspection confirms no shared expectation or inference from order.
- **B · F2 and T12-09** — Both totals match independent admitted counts for every scenario. Joint corruption and inconsistent evidence fail without partial output. Inspect evidence provenance and run isolation.
- **C · F3** — Exact fit and overflow produce the specified terminal outcomes and retained charges. Both offline responders use the bound. Runtime diff is documentation only and states caller responsibility.
- **D · R1 and R2** — All required checks and commands pass on the reviewed changes. Preserve baseline coverage, command behavior and scope. No unapproved file changes.

## 18. Completion checklist

- [ ] Dan approves this contract. Coding agent writes only the section 8 understanding report using `AGENTS.md` §3 and stops.
- [ ] Dan separately approves implementation against the latest report. Coding agent implements F1–F3, reviews the diff, hands off section 15 and waits for Dan’s results.
- [ ] Coding agent reconciles evidence against A–D, applies `AGENTS.md` §§6–7 and 12, writes `docs/implementation/standalone/m02-fix-01/task-01/task_completed_summary.md` and stops.
- [ ] Planner independently reviews the report and changes. Dan accepts the task and separately authorizes both standalone record updates.
- [ ] Only then, coding agent updates `docs/implementation/standalone/m02-fix-01/checklist.md` and `docs/implementation/standalone/m02-fix-01/checklist_completion_summary.md` per `AGENTS.md` §8. Preserve history and record revision, objective, task outcome, files, integration and regression evidence, approvals, limitations, risks and status. If prior entries are missing, reconcile each prior contract’s section 18 with its completion report and Dan’s decisions. Ask Dan about missing or conflicting evidence or an absent checklist before recording affected outcomes.
- [ ] Stop after both updates for planner review and Dan’s decision. No additional work or module progression follows automatically.

## 19. Known constraints and assumptions

The scoped Module 02 issue record covers all three findings. No repository-wide `docs/known-issues.md` or `docs/failure-log.md` was present at inspection. The 303-test baseline is historical. This task checks returned fixture text using a character proxy. It cannot prevent generation costs or verify provider token usage. If fixture behavior conflicts with the approved allowance, the source interfaces change materially or another scope change is needed, pause and present the smallest adjustment to Dan. Leave issue status changes to Dan.
