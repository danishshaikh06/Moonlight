# Moonlight · Module 02 · Task 06 — Dependency Evaluation

**PROPOSED · Contract revision 1 · Awaiting Dan’s contract approval**  
30 December 2026 · Agent Fundamentals · [Locked revision 1](../checklist.md) · Task 06 of 12

## 1. Task overview

Determine which steps are ready, blocked or completed. The locked verification requirement is that unmet prerequisites prevent premature execution. Dependency evaluation supplies the eligible IDs. A future caller will enforce that boundary when selecting work.

**Baseline.** Inspected remote [main at b11fca1f7b1b71a7b4d24cfa749644ade62f55fd](https://github.com/danishshaikh06/Moonlight/tree/b11fca1f7b1b71a7b4d24cfa749644ade62f55fd). Dan accepted Task 05. Both module records confirm review and acceptance. The earlier pending-review note in its completion report predates those decisions. [PR #2](https://github.com/danishshaikh06/Moonlight/pull/2) merged with the reviewed source and test fingerprints. The [main check](https://github.com/danishshaikh06/Moonlight/actions/runs/52704576486) passed all four phases and 196 tests. No existing dependency evaluator or nested rulebook was found in this revision. Local changes are unverified.

Task 05 is the sole direct checklist dependency. Approval of this contract allows only the understanding stage. Dan separately authorizes implementation against the latest understanding report.

## 2. Objective and purpose

A valid plan can list a review before its prerequisites. Reading the first unfinished step would then let a worker review an untested implementation. Return an explicit, deterministic partition of the plan for one trusted progress snapshot. Future runtime code can restrict its choices to ready IDs and keep completed work out of consideration.

## 3. Scope of implementation

Add one synchronous, side-effect-free runtime function, one immutable result type and one matching unittest module. Use the existing validated plan. Only Section 8 paths are in scope. All existing source, tests, configuration and tooling remain unchanged. This is one assignment. No execution or storage.

## 4. What to do

- Classify every declared ID exactly once. Preserve plan declaration order within each group, including when prerequisites appear later.
- Treat an incomplete step as ready only when every direct prerequisite is already complete in the supplied snapshot. An incomplete root is ready. A blocked step has at least one unmet prerequisite.
- Reject the entire snapshot if it claims completion of a step without all its prerequisites. Never silently repair progress or infer completion from readiness.
- Demonstrate the authentication example in Section 11 with the real Task 05 parser. Each call returns a fresh snapshot. No progress survives a call.

## 5. How to do it

1. **Inspect only.** After Dan approves this contract, read it fully, the root and applicable nested AGENTS.md instructions and Section 7 inputs. Confirm checkout root, branch, HEAD, staged, unstaged and untracked files with read-only inspection. Apply AGENTS.md exclusions to searches and diffs. Check for prior reports or conflicting implementations. Protect pre-existing work. Stop on material drift.
2. **Write only the understanding report.** Use eleven short numbered items covering objective, observable behavior, approach and sequence, exact existing paths to modify and why, exact paths to create and why, practices, exclusions, tests and Dan’s commands, expected results, ambiguities or risks, and proposed deviations with reasons. Distinguish gated records from implementation. Use “None” where appropriate. End with **Awaiting Dan’s approval to implement this task.** Stop the turn. No installs, formatting, scaffolding, tests or other edits. After corrections revise only that report and wait again.
3. **After separate approval**, recheck the checkout. In the new runtime module declare the result type and function from Section 11. Document completion provenance, ordering, invalid progress and the limits of readiness.
4. **Validate once.** Apply Section 13 in order. Collect declared IDs from the already validated steps. Check completion entries before hashing them. Build a local membership set once. Retain the original immutable plan.
5. **Evaluate in declaration order.** For each step check whether every predecessor belongs to the supplied completion set. If completed with a missing predecessor, reject the whole call. Otherwise place its ID into exactly one group using Section 4. Never add newly ready IDs to the completion set. Return tuple fields only after the full scan succeeds.
6. **Write tests** from Section 15 using real protocol objects and independent expected values. Inspect every changed line and all new files, including untracked files. Compare the diff, file identities and behavior to this contract. Report any unapproved discrepancy before going further.
7. **Hand off to Dan** with commands, actual HEAD, scope and Git blob fingerprints for both Python files. Say **Awaiting Dan’s test results** and stop. Neither agent runs checks. Follow Section 18 for evidence, reporting and the later gated records.

## 6. What NOT to do

- Do not change the plan schema, parse JSON in the evaluator, duplicate graph validation, resort the plan, recursively traverse ancestors or maintain a second graph. Do not scan the entire plan for each edge.
- Do not select a winning step, mark work complete, track attempts, infer success from a tool response, schedule, dispatch, retry or start a loop. No run history, persistence, quotas or state machine.
- Do not equate dependency blockage with an agent’s blocked decision. Do not call the permission reader, model, tools or handlers. Never add authority fields to a plan.
- No new framework, dependency, package export, script, CLI, CI change, skip, suppression, unrelated cleanup or broad cast hiding a type error. No changes to earlier tasks or creation of future task files.
- No Git writes, branches, worktrees, publication, live systems, deployment or CI triggers. Dan controls all version-control actions.

## 7. Existing files and components to inspect

All paths are relative to the Moonlight checkout.

| Read-only paths during implementation | Reason |
|---|---|
| `AGENTS.md` and any applicable nested instructions | Approval stops, inspection restrictions, placement and verification |
| `docs/implementation/module-02/checklist.md`, `docs/implementation/module-02/checklist_completion_summary.md` | Confirm locked scope and accepted prerequisite |
| `docs/implementation/module-02/task-05/task.md`, `docs/implementation/module-02/task-05/task_completed_summary.md` | Plan invariants, trust boundary, fixture and evidence |
| `docs/implementation/module-02/task-06/task.md` | Current approved contract. Inspect any existing sibling reports before writing |
| `src/moonlight/protocol/execution_plan.py`, `tests/protocol/test_execution_plan.py` | ExecutionPlan, PlanStep, parse_execution_plan, limits, L02, L07 and L18 |
| `src/moonlight/runtime/execution_context.py`, `src/moonlight/runtime/tool_turn.py`, `tests/runtime/test_execution_context.py` | Runtime conventions and existing authority and action boundaries |
| `src/moonlight/runtime/__init__.py`, `tests/runtime/__init__.py` | Existing package markers |
| `.python-version`, `pyproject.toml`, `uv.lock`, `scripts/check.sh`, `scripts/run_tests.py`, `.github/workflows/ci.yml` | Current pins, discovery, strict checks and tested revision |

## 8. Files expected to be created or modified

Use the existing Moonlight repository root, historically `/home/danish/projects/Multi-Agent-System/moonlight` in WSL. Verify locally. Reuse `docs/implementation/module-02/`, `src/moonlight/runtime/` and `tests/runtime/`. **NEW FOLDER** `docs/implementation/module-02/task-06/` holds this task’s three records only. Dan creates it on placement.

| Order and owner | Repository-relative path | Folder and action | Responsibility, consumers and verification |
|---|---|---|---|
| 0 · Dan | `docs/implementation/module-02/task-06/task.md` | New folder, place planner contract | Uses locked item 06. Dan reviews and coding agent reads |
| 1 · Coding agent | `docs/implementation/module-02/task-06/task_summary.md` | Task folder now exists, create | Contract and checkout understanding. Dan checks before implementation |
| 2 · Coding agent | `src/moonlight/runtime/dependency_evaluation.py` | Existing folder, create after approval | DependencyEvaluation and evaluate_dependencies consume ExecutionPlan and trusted IDs. Future runtime reads the result. Verified by the next file |
| 3 · Coding agent | `tests/runtime/test_dependency_evaluation.py` | Existing folder, create | DependencyEvaluationTests uses real evaluator and parser. Dan verifies D01–D16 through current discovery |
| 4 · Coding agent | `docs/implementation/module-02/task-06/task_completed_summary.md` | Existing task folder, create after evidence or concrete blocker | Maps reviewed changes and Dan’s evidence to A–E for independent review |
| 5 · Coding agent | `docs/implementation/module-02/checklist.md` | Existing folder, gated append | Record verified outcome and decisions from report and approvals. Dan and planner check history |
| 5 · Coding agent | `docs/implementation/module-02/checklist_completion_summary.md` | Existing folder, gated update | Record evidence, limitations and acceptance for progress review. Cross-check with checklist |

Only the final two rows modify existing files, subject to Section 18. No other modifications, moves, renames, deletions, package markers or placeholder reports.

## 9. Architectural requirements

**Proposed for Dan’s approval.** Use a pure function and a frozen keyword-only dataclass, following the runtime’s existing dataclass convention. A tuple input makes duplicate claims detectable before conversion to a set. Returning ordered ID tuples avoids duplicating instructions or retaining a mutable scheduler. The cost is a fresh scan per snapshot, appropriate for at most 128 steps. Target expected O(V + E) time and O(V) additional storage for V steps and E links.

Runtime imports the existing protocol model. Protocol stays independent of runtime. A trusted caller owns the binding between this specific plan, run and evidence of successful completion. A completed set must contain every immediate prerequisite of each member. Applying that rule to every member also covers all ancestors without recursion. Rejecting inconsistent snapshots prevents a falsely completed intermediate step from unlocking its descendants.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Keep validation and classification readable. Extract a private helper only if it removes meaningful complexity. No generic graph abstraction.
- **Architecture.** Use explicit parameters, local collections and one-way dependencies. Reuse the validated plan and avoid circular imports or hidden state.
- **Quality.** Type the full public interface and local collections where needed. Use meaningful names and existing limits. Handle failures explicitly. Remove unused code and explain only non-obvious invariants.
- **Maintainability.** Keep docstrings accurate about trust and ordering. Follow repository naming, Ruff and basedpyright settings. Avoid speculative options, caching and unrelated changes.
- **Security.** Treat instructions as opaque. Validate progress before use, disclose no payloads or credentials and leave server-side authorization with the trusted caller. Use no external privileges.
- **Testing.** Use real models and independent assertions. Cover failure, recovery, integration and boundaries. Never mock away evaluation, suppress diagnostics or weaken prior checks.
- **Change control.** Inspect the checkout before edits, preserve local work, review every added path and obtain Dan’s approval before material deviations. Keep permitted formatting scoped to the two new Python files and refresh stale evidence.

## 11. Required inputs and outputs

Public module `moonlight.runtime.dependency_evaluation`.

| Interface | Contract |
|---|---|
| `evaluate_dependencies(plan: ExecutionPlan, *, completed_step_ids: tuple[str, ...]) -> DependencyEvaluation` | Required validated plan and required keyword-only tuple. Use `()` explicitly for no progress. No defaults or implicit coercion |
| `DependencyEvaluation` | Frozen keyword-only dataclass with exactly three required fields in order, `ready_step_ids`, `blocked_step_ids`, `completed_step_ids`. Each is `tuple[str, ...]`. Standard value equality. No behavior that changes progress |

Accept a normal, validated instance of the exact Task 05 ExecutionPlan class. Accept only an exact built-in tuple of distinct exact built-in strings matching IDs in this plan. Input order has no chronological meaning. Compare case sensitively without normalization. The result must partition all IDs with no omissions, overlaps or duplicates. All groups follow plan order. No instructions, status metadata or context appear in the output.

**Authentication example.** Use the Task 05 diamond in declaration order `review, spec, implement, tests`. Review requires tests and implement. Both require spec. Spec has no prerequisites. Each row is an independent call. A dash denotes an empty tuple.

| Supplied completed IDs | Ready | Blocked | Completed in plan order |
|---|---|---|---|
| — | spec | review, implement, tests | — |
| spec | implement, tests | review | spec |
| implement, spec | tests | review | spec, implement |
| tests, implement, spec | review | — | spec, implement, tests |
| tests, implement, spec, review | — | — | review, spec, implement, tests |

A snapshot containing only implement is invalid. Completing spec and implement leaves review blocked until tests is also recorded complete.

## 12. Dependencies and integration requirements

Use the existing standard library and protocol. Verified pins are uv 0.14.0, managed CPython 3.11.18, uv_build 0.12.5, Pydantic 2.14.4, pydantic-core 2.50.5, Ruff 0.17.8 and basedpyright 1.40.3. No dependency, lock, environment, workflow, database, migration, service or configuration changes. The new paths are already covered by current checks. No production call site is connected in this task. If rollback is needed, Dan controls reversion of the two Python additions together while preserving task history.

## 13. Error handling requirements

Apply these checks in order. Error text below is exact for supplied values. Raise the built-in class with that single message. Return no partial result.

| Order | Condition | Outcome |
|---|---|---|
| 1 | Missing, extra or incorrectly bound arguments | Native TypeError, wording unrestricted |
| 2 | Wrong plan type, including a subclass or raw document | TypeError with `Expected ExecutionPlan` |
| 3 | Progress is not an exact tuple | TypeError with `Expected completed step ID tuple` |
| 4 | More completion entries than plan steps | ValueError with `Invalid completed steps` before inspecting entries |
| 5 | Any member is not an exact string | TypeError with `Expected string step IDs` before membership checks |
| 6 | Empty, oversized, unknown, incorrectly cased, padded or repeated ID | ValueError with `Invalid completed steps`. Check length against the existing MAX_STEP_ID_CHARS before hashing. Exact membership covers syntax |
| 7 | Any completed step lacks a completed predecessor | ValueError with `Inconsistent completed steps` |

Never interpolate values in errors or log the input. Do not catch unexpected internal exceptions. No retries, fallback, retained errors or cancellation handling. Repeating identical valid inputs produces equal results. A rejected snapshot must not affect a later one.

## 14. Security requirements

Only a trusted application caller may supply the progress tuple. Never derive completion from model text, a proposed plan field, a tool request, a failed attempt or a permission claim. A ready step satisfies prerequisites only. It confers no grant, approval or proof of successful execution. A dependency-blocked step remains ineligible even when its instruction demands execution. Never expose instructions in diagnostics, execute content, invoke callbacks or access secrets.

IDs are local to a plan. The evaluator cannot detect a different run’s progress if its IDs and graph happen to agree. The caller must supply a matching snapshot. Raw proposals always go through Task 05’s parser upstream. Deliberately forged or mutated Python model internals and validation-bypass constructors are outside this trusted interface.

## 15. Testing instructions

The coding agent writes exactly 16 discoverable unittest methods named `test_d01_…` through `test_d16_…` in `DependencyEvaluationTests`. Dan executes all checks. Use subtests for variants. Build real validated plans with synthetic instructions. Use the real parser for the diamond. Keep fixtures in this test file, without importing another test module’s private helpers.

For every success assert all three ordered tuples, exact partition and unchanged inputs. For every rejection check the exact exception class and Section 13 args except native binding text. All calls must leave no external effects. Inspect imports and call sites for absence of I/O, permission reads, scheduling, logging and dispatch. Use narrowly typed invalid fixtures, never ignore directives.

| ID · criterion | Setup and action | Expected result |
|---|---|---|
| D01 · A | Evaluate a single root A with empty progress and then with A complete | First only A ready, then only A completed. Exact result class and tuple fields |
| D02 · A,B | Declare chain C requiring B, B requiring A, then root A. Evaluate empty, A, then A and B | Only A, then B, then C ready. Initially C and B blocked in that order. No cascading readiness |
| D03 · A,B,D | Parse the Section 11 authentication plan and evaluate the first two rows | Exact row outputs. Both branches ready together only after spec |
| D04 · A,B | Evaluate the third row and its mirror with only tests and spec completed | Review stays blocked in both. Only the unfinished branch is ready |
| D05 · A,B | Evaluate the final two rows with completion IDs supplied out of order | Review becomes ready only after both branches. All completed leaves both other groups empty |
| D06 · A,B | Declare Z, a, A as roots and child requiring a. Complete A then evaluate independently with a complete | First ready Z and a, child blocked. Second ready Z, A and child. Exact case and declaration order |
| D07 · B,C | On the chain in D02 submit B alone, C alone, then C and B without A. On the diamond submit review, implement and spec without tests | Each fails as inconsistent, including a missing indirect ancestor. Return no partial groups |
| D08 · C | On a plan containing A and B submit A twice, a missing ID, lowercase a, empty text, padded A and 65 characters separately | Each fails with invalid completed steps. Duplicate case stays within the count limit |
| D09 · C | Supply null, raw JSON, a dictionary, a PlanStep and a valid ExecutionPlan subclass instance as plan. Also pair invalid plan with invalid progress | Wrong-plan TypeError takes precedence. No implicit parsing |
| D10 · C | Supply null, string, list, set, frozenset, dictionary, tuple subclass and a recording generator as progress | Wrong-container TypeError for each. Generator never advanced |
| D11 · C | Use a two-root plan. Try single entries null, bool, integer, list and str subclass. Try unknown string followed by null. Then supply three nulls | Member TypeError precedes membership failure. Excess count fails first with invalid completed steps |
| D12 · C | Omit plan, omit progress, supply progress positionally and add an unexpected keyword in separate calls | Native TypeError on each call |
| D13 · A,D | Inspect dataclass fields and tuple types. Attempt ordinary field assignment, tuple item mutation on nonempty ready IDs and positional result construction. Compare two equal evaluations | FrozenInstanceError, TypeError and TypeError respectively. Distinct equal results. Initial result and plan dump unchanged |
| D14 · B,D | Evaluate the same plan with empty, valid partial, inconsistent and empty snapshots. Retain the first two results | Fixed inconsistent error, successful recovery, first and last equal, earlier results unchanged |
| D15 · B,D | Parse two independent plans with IDs A and B. In one B requires A, in the other A requires B. Include grant-like instruction text. Interleave calls with empty progress | Only A ready in the first, only B in the second. Opposite ID blocked. Repeating the first is stable. No instruction text in result. Check a private unknown ID stays out of exception str and repr |
| D16 · A,B,C | Build 127 roots S0 through S126 and a join requiring all of them. Supply first 126 complete, then all roots reversed, then all 128 IDs. Finally add one excess ID | Only S126 ready and join blocked, then only join ready, then all completed in plan order. Excess rejected. No timing threshold |

Use source inspection for bounded work and lack of operational effects. No network, authentication, persistence, async jobs or shared mutable state are introduced. Interleaved calls and input preservation exercise isolation. No live service, concurrency harness or benchmark is needed.

### Verification handoff for Dan

From the verified Moonlight root in WSL with Bash, uv 0.14.0 on PATH and access to the locked environment sources, Dan runs the mandatory command without arguments. It selects managed Python 3.11.18 and syncs the locked dev group.

```bash
./scripts/check.sh
echo $?
```

Require setup and four phases at exit 0, Ruff lint and format check over src, tests and scripts, basedpyright with zero errors and warnings, and unittest through `scripts/run_tests.py`. Expect `4 passed, 0 failed`, overall exit 0, **212 discovered and run** comprising all 196 baseline IDs and D01–D16, zero failures, errors, skips, expected failures, unexpected successes and discovery errors. Compare actual IDs against the baseline and investigate any discrepancy. Never change discovery to force counts.

Optional focused diagnosis for Dan after synchronization follows. Expect 16 passes and exit 0. It cannot replace the full check.

```bash
uv run --no-sync python -m unittest -v tests.runtime.test_dependency_evaluation
echo $?
```

Request actual commands, versions, phase and overall exits, IDs, counts, warnings and sanitized diagnostics. Match local evidence to HEAD plus file fingerprints, including untracked work. Match applicable GitHub Actions Moonlight checks to the recorded checkout SHA, including the PR merge checkout where relevant. Record job links and compare the two blobs. Require passing applicable checks for the current candidate. No agent may launch tests, verification scripts, benchmarks or CI. After edits or formatting identify stale evidence and give Dan the affected commands again.

## 16. Expected results and gains

A caller can present one validated plan and a trustworthy snapshot and obtain all eligible IDs without replaying prior calls. In the authentication example an incomplete test branch keeps review out of the ready group even when implementation has finished. Invalid progress cannot release descendants. This delivers the prerequisite decision needed by the future worker loop. Execution, evidence collection and end-to-end enforcement remain outside this task.

## 17. Acceptance criteria

| ID | Required outcome | Evidence |
|---|---|---|
| A | Exact API, immutable ordered partition, no missing or duplicate IDs, correct empty and terminal states | D01–D06, D13, D16 and interface inspection |
| B | Only incomplete steps with every prerequisite completed are ready. No premature joins, inferred progress or state leakage | D02–D07, D14–D16 and scan inspection |
| C | Invalid, unknown, duplicated, oversized and inconsistent snapshots rejected predictably before returning any result | D07–D12, D15–D16 and error review |
| D | Real Task 05 interoperability, independent calls, no side effects, hidden authority, scheduling or protocol changes | D03, D13–D15 and dependency inspection |
| E | Approved files and gates, retained baseline IDs, current local and applicable hosted checks pass on matching changes | Diff, reports, approval evidence, fingerprints, full results and CI links |

## 18. Completion checklist

- [ ] Confirm Dan approved the contract and separately approved implementation against the latest understanding report before code changes.
- [ ] Inspect staged, unstaged and untracked files, confirm only the two permitted Python additions for implementation, and record any approved deviations. Preserve all prior records.
- [ ] Hand off to Dan and wait. Reconcile A–E with direct inspection, Dan’s results and applicable CI separately. Identify all stale, failed or missing evidence.
- [ ] Coding agent first creates `docs/implementation/module-02/task-06/task_completed_summary.md` after reviewing evidence or identifying a concrete blocker. Record implementation and approach, every file action and purpose, per-criterion outcomes, approval references, commands, revision, fingerprints, counts, exits, warnings, coverage, security, regressions, deviations with reasons and approvals, limitations, unverified paths, issues and debt. Use “None” where appropriate.
- [ ] Give exactly one status. COMPLETED requires all mandatory evidence. COMPLETED WITH KNOWN ISSUES allows only documented nonblocking issues after all mandatory checks pass. BLOCKED covers missing evidence or decisions. FAILED covers confirmed required failures. Missing or skipped required checks preclude completion.
- [ ] After creating the report, request Dan’s separate permission for both record updates, to take effect only after independent review and explicit acceptance. Stop. Do not edit either record while waiting.
- [ ] Only after planner review, Dan’s explicit Task 06 acceptance and his express authorization for both updates may the coding agent update `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md`. Documentation permission alone cannot establish acceptance.
- [ ] If any prior task is missing from either record, inspect Section 18 of each relevant `task.md` under `docs/implementation/module-02/task-01/`, `task-02/`, `task-03/`, `task-04/` or `task-05/` within that same module. Cross-reference each sibling `task_completed_summary.md` with evidence of Dan’s approvals and acceptance. Ask Dan about gaps or conflicts before recording affected outcomes.
- [ ] Once authorized, update both records accurately with verified outcomes, evidence, review and approval history. Preserve prior decisions, historical paths and locked order. Never infer acceptance or mark unverified work complete. Stop after the authorized updates. No later assignment.

## 19. Known constraints and assumptions

The function signature, tuple input, immutable result, order and rejection of inconsistent completion claims are proposed decisions for approval within locked item 06. An empty tuple is explicit initial progress. No caller yet supplies verified production progress. Readiness says nothing about permission, feasibility, running work or external resource availability. No automatic step selection is promised.

Pause and ask Dan if the actual checkout changes plan semantics, contains competing evaluation logic, has conflicting instructions or requires another file, interface or dependency. Preserve the approved scope and existing behavior until resolved.
