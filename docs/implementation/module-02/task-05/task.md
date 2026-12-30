# Moonlight · Module 02 · Task 05 — Planning and Task Decomposition

**PROPOSED · Contract revision 1 · Awaiting Dan’s approval**  
30 December 2026 · Agent Fundamentals · [Locked checklist revision 1](../checklist.md) · Task 05 of 12

## 1. Task overview

Deliver one validated representation of an assignment decomposed into steps and prerequisites. The locked verification requirement is rejection of invalid references and cycles. Tasks 03 and 04 are accepted dependencies. Four of twelve module tasks are accepted.

**Evidence and decision record.** The planner inspected [GitHub main at 7e7d64e](https://github.com/danishshaikh06/Moonlight/tree/7e7d64ee99b5897d81df4d6c1f873addcf6dce99), including the current package layout, tests, configuration, check script, test runner and workflow. No existing execution-plan model or prerequisite validator was found. Local and uncommitted work must be checked separately.

On 30 December 2026, Dan stated that he personally reviewed and approved `docs/implementation/standalone/ci-01/task-01`. This records **Dan’s decision only**. The planner did not review CI-01. It is outside the module count. Task 05 must independently pass the current checks.

**First stop.** After contract approval the coding agent may inspect and write only the understanding report. Wait for Dan’s separate implementation approval.

## 2. Objective and purpose

A final answer or tool proposal cannot represent a multi-step assignment reliably. For example, implementing sign-in and writing tests can both depend on defining the authentication contract. A final review can then depend on both branches. A misspelled step ID or a dependency loop makes that decomposition unusable.

Turn one untrusted decomposition reply into a stable, immutable plan or reject the whole reply. A downstream consumer needs to know which prerequisites were declared without inferring relationships from prose or array order. This task establishes that input boundary. It does not determine which steps may run.

## 3. Scope of implementation

Create one protocol module and one matching unittest file under the existing protocol packages. Include strict typed steps, whole-plan validation, a bounded JSON entry point and a generated input schema. Demonstrate a real Task 03 context paired by trusted test code with a deterministic authentication-plan reply. Preserve Task 04’s independent decision protocol.

Only Section 8’s paths are allowed. No modifications to existing product code, tests, packages, CI or configuration. No deletion, move or rename. Documentation updates have the separate gates in Section 18.

## 4. What to do

- Accept a nonempty, ordered collection of named steps with explicit prerequisites. Preserve forward references, branching, joins, standalone steps and author order.
- Reject duplicate step IDs, duplicate prerequisites, self-dependencies, unresolved references and cycles anywhere, including disconnected components. No partial plans.
- Return immutable typed data. Generate a fresh validation schema from the same models. Keep validation deterministic and independent of execution state.
- Prove that identical local step IDs can occur in different assignments without shared mutable state, and that the two existing decision formats cannot accidentally become plans.

## 5. How to do it

**0 · Placement.** Dan places this document in Section 8’s new task directory. Read the contract and applicable repository instructions. Check the actual branch, HEAD, tracked changes, staged changes, untracked files and existing task records using read-only inspection. Follow AGENTS.md’s planner-only file exclusions. Compare to Section 1. Protect unrelated work. Stop on consequential drift or contradictory instructions.

**1 · Understanding only.** Create the short report with eleven numbered items covering objective, observable behavior, implementation sequence, exact existing paths to modify and why, exact new paths and why, practices, exclusions, tests and Dan’s commands, expected results, ambiguities or risks, and deviations. Separate deferred documentation from implementation paths. Say “None” where appropriate. End with **Awaiting Dan’s approval to implement this task.** Stop. No installs, scaffolding, code, tests, formatting or other writes. If corrected, revise only that report and wait again.

**2 · Protocol implementation after approval.** Recheck the checkout. Define the two models and functions in Section 11. Use Pydantic v2 with strict mode, forbidden extra fields and frozen models at both levels. Use immutable tuples for both collections. Convert decoded JSON lists to tuples with a narrowly scoped before-validator, without modifying the input. Allow exact tuples for typed Python construction. Reject other containers and never coerce scalar values into singleton lists. Preserve item-level validation. Use field constraints for lengths and identifier syntax. Validate nonblank instructions without trimming them.

**3 · Whole-plan invariants in the same file.** Validate graph semantics in an after-model validator so ordinary direct model validation also enforces them. Use the following order.

1. Complete field and nested-step validation first.
2. Collect all declared IDs in a set. Reject duplicates before building any dictionary that would overwrite them.
3. Visit steps in input order. For each, reject repeated prerequisites, self-reference and undeclared IDs. Compare exact strings. Resolve references against the complete ID set, allowing later declarations.
4. Construct one local mapping from step ID to predecessor IDs, including roots with no prerequisites. Use Python’s standard-library graphlib.TopologicalSorter and call prepare once to check the entire graph. Translate CycleError into a fixed validation failure. Never return a partially usable graph. Do not call get_ready, done or static_order.
5. Return the original validated model with step and prerequisite order unchanged. Discard the working graph. No global graph, cached assignment or stored sort order.

**4 · Public boundary in the same file.** Decode once with the existing decode_decision_object. Pass the decoded dictionary to ExecutionPlan.model_validate in strict mode. Apply Section 13’s safe error mapping. Generate the validation schema from ExecutionPlan in validation mode on each request. Add concise docstrings identifying the proposal boundary and the graph constraints that runtime validation enforces.

**5 · Tests.** Write only Section 15’s test file. Use real models, decoder, decision parser and execution context. Do not add fixtures to production code. No automated checks by either agent.

**6 · Review and handoff.** Inspect all changed and untracked lines, imports and file placement. Report Dan’s exact commands and file identities. Stop for results. Steps 7 and 8 are the completion report and separately approved records in Section 18.

## 6. What NOT to do

- Do not infer missing prerequisites, create missing nodes, merge duplicate steps, reorder the plan, silently repair malformed JSON or drop a cyclic component.
- Do not calculate ready, blocked or completed steps. No schedule, status flags, worker assignment, plan execution, action history, budget accounting, cancellation machinery, retries or orchestration.
- Do not add a fourth AgentDecision variant or embed a plan in FinalDecision.answer. No implicit conversion between plan, decision and tool envelopes. No new responder, prompt, provider call or invocation of run_turn.
- Never accept model-supplied scope, authority, credentials, handlers, tool arguments or approval fields in the plan envelope. Never run instructions or treat a step as a create_task invocation.
- No duplicate decoder, graph package, new dependency, external service, database, CLI, global state, new package export or general-purpose framework. No recursive traversal of arbitrary paths, enumeration of all cycles or repeated full scans for each edge.
- No Git writes, CI triggers, deployment, unrelated formatting, test weakening, ignores, broad casts to hide errors or modifications to prior reports. No later assignment.

## 7. Existing files and components to inspect

All paths are repository-relative. Review these before the understanding report. The inspected tree contains only the root AGENTS.md. Recheck for local nested rules.

| Files | Why |
|---|---|
| `AGENTS.md` and any applicable nested instructions | Approval, checkout, testing, formatting and access rules |
| `docs/implementation/module-02/checklist.md`, `docs/implementation/module-02/checklist_completion_summary.md`, `docs/implementation/module-02/task-05/task.md` | Locked boundaries, approved history and current assignment |
| `docs/implementation/module-02/task-03/task.md`, `docs/implementation/module-02/task-03/task_completed_summary.md` | Trusted scope and per-run isolation |
| `docs/implementation/module-02/task-04/task.md`, `docs/implementation/module-02/task-04/task_completed_summary.md` | Previous schema, error boundary and transport decisions. Historical paths predate the reorganization. |
| `src/moonlight/protocol/decision_json.py` | MAX_DECISION_CHARS, decode_decision_object, duplicate-key and number checks |
| `src/moonlight/protocol/agent_decision.py`, `src/moonlight/protocol/model_request.py` | Strict validation, decision types, safe errors and scoped assignment data |
| `src/moonlight/runtime/execution_context.py`, `src/moonlight/runtime/tool_turn.py` | AgentExecutionContext, bound permission reader and existing tool-only boundary |
| `src/moonlight/agents/agent_registry.py`, `src/moonlight/agents/agent_permissions.py` | Registered planner identity and authority ownership |
| `tests/protocol/test_agent_decision.py`, `tests/runtime/test_execution_context.py`, `tests/integration/test_tool_turn.py` | Real fixtures, exception checks, isolation and regression conventions |
| `src/moonlight/protocol/__init__.py`, `tests/protocol/__init__.py` | Existing package markers. Leave untouched. |
| `README.md`, `.python-version`, `pyproject.toml`, `uv.lock`, `scripts/check.sh`, `scripts/run_tests.py`, `.github/workflows/ci.yml` | Current task verification contract, environment and discovery |

## 8. Files expected to be created or modified

Root is the existing Moonlight checkout, previously reported at `/home/danish/projects/Multi-Agent-System/moonlight` in WSL. Confirm locally. Reuse the existing module and protocol directories. **NEW FOLDER** `docs/implementation/module-02/task-05/` holds this contract and only its own two reports. Dan creates it when placing this file. No new Python package or initializer is needed.

| Order · responsible party | Exact path | Folder and action | Responsibility, dependencies, consumer and verification |
|---|---|---|---|
| 0 · Planner supplies, Dan places | `docs/implementation/module-02/task-05/task.md` | New task folder · place once | Contract based on locked item 05. Coding agent reads. Dan approves. |
| 1 · Coding agent | `docs/implementation/module-02/task-05/task_summary.md` | Task folder exists after placement · create | Summarize understanding against contract and checkout. Planner reviews. Dan authorizes implementation separately. |
| 2–4 · Coding agent | `src/moonlight/protocol/execution_plan.py` | Existing folder · create | PlanStep, ExecutionPlan, parse_execution_plan and execution_plan_json_schema. Uses the shared decoder, Pydantic and graphlib. Supplies validated plans for downstream consumers. Tested by the next row. |
| 5 · Coding agent | `tests/protocol/test_execution_plan.py` | Existing folder · create | ExecutionPlanTests uses real protocol and runtime fixtures. Discovered by scripts/run_tests.py. Verify L01–L18 and the complete check command. |
| 6 · Coding agent | No file | Handoff only | Dan verifies the exact candidate. Preserve counts, exits and identities. |
| 7 · Coding agent | `docs/implementation/module-02/task-05/task_completed_summary.md` | Existing task folder · create | Contract, inspection and Dan’s evidence feed the independent review. Verify against Sections 17–18. |
| 8 · Coding agent, gated | `docs/implementation/module-02/checklist.md` | Existing module folder · append after authorization | Preserve the lock and record verified outcomes and decisions. Dan and planner check history against reports. |
| 8 · Coding agent, gated | `docs/implementation/module-02/checklist_completion_summary.md` | Existing module folder · update after authorization | Record verified progress using report, review and acceptance evidence. Planner checks consistency. |

All other paths remain read-only. No existing code or test file changes, moves, renames, deletions or placeholder reports. If any other edit appears necessary, stop for Dan.

## 9. Architectural requirements

**Proposed decision for Dan.** Keep the plan in protocol because it describes a whole assignment’s proposed decomposition. Task 04’s tool, final and blocked variants describe individual decisions. Combining them would change an accepted interface. The new module depends on the transport helper only within Moonlight. Runtime code does not import the new module yet.

The trusted caller pairs the parsed result with the correct AgentExecutionContext. Context and callbacks never enter the plan schema. The integration fixture proves the two can be used together without side effects. The parser cannot establish assignment provenance or judge whether the proposed steps actually satisfy the request.

Explicit reference checks must precede graphlib because predecessor-only nodes can be introduced implicitly. A standard-library cycle check avoids a custom traversal and an extra dependency. Target linear work and auxiliary storage in steps plus prerequisite links, in addition to document decoding. No scheduling behavior is exposed.

References: [Python 3.11 graphlib](https://docs.python.org/3.11/library/graphlib.html), [Pydantic validators](https://docs.pydantic.dev/latest/concepts/validators/), [Pydantic model configuration](https://docs.pydantic.dev/latest/concepts/config/). Approval covers the proposed schema and boundaries below. Escalate material changes before implementation.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity** — Keep fields, graph checks and the parser focused. Use named constraints and one small private helper only where it removes real repetition.
- **Architecture** — Keep dependency direction explicit. Reuse transport validation. Keep protocol independent of runtime, policy, tools, tests and scripts. No circular imports.
- **Quality** — Use descriptive names, explicit annotations, typed validators and fixed errors. Remove unused code. Explain non-obvious graph checks without narrating routine operations.
- **Maintainability** — Follow existing Pydantic v2 and unittest conventions. Document the shape, limits, ordering and trust boundary. Avoid speculative configuration and abstraction.
- **Security** — Validate untrusted data before use. Keep authority in trusted application code. Never expose secrets, payloads or internal diagnostics. No evaluation of strings or operational effects.
- **Testing** — Verify real observable behavior, error paths and isolation. Never mock the decoder or cycle detection. Do not weaken existing checks or introduce suppressions.
- **Change control** — Inspect first, preserve local changes and review all new paths. Explain deviations, obtain approval and refresh affected evidence. Keep any authorized formatting separate.
## 11. Required inputs and outputs

**Public API** in `moonlight.protocol.execution_plan`

| Symbol | Contract |
|---|---|
| PlanStep | Frozen Pydantic model. Required fields step_id: str, instruction: str and depends_on: tuple[str, ...]. No extras. |
| ExecutionPlan | Frozen Pydantic model. Only required field steps: tuple[PlanStep, ...]. No extras. |
| parse_execution_plan(response: str) -> ExecutionPlan | Only public untrusted-text entry point. Accept one exact built-in str. Return a complete validated plan with no side effects. |
| execution_plan_json_schema() -> dict[str, Any] | Fresh validation-mode JSON Schema for the plan and its step definitions. No cached mutable result. |

**Proposed limits for contract approval**

- Use the existing inclusive 65,536-character document cap, counting whitespace. No duplicate constant or custom JSON parsing.
- Define MAX_PLAN_STEPS = 128. Require 1–128 steps. Each depends_on array is required and may have 0–127 entries. Derive the upper bound from MAX_PLAN_STEPS. Use [] for roots.
- Define MAX_STEP_ID_CHARS = 64. Require 1–64 ASCII characters. First character must be an ASCII letter. Remaining characters may be ASCII letters, digits, underscore or hyphen. Use the same anchored pattern and bounds for declarations and references. Match the whole value. No trimming, case folding or implicit conversion. A and a are distinct.
- Define MAX_INSTRUCTION_CHARS = 2000. Require 1–2,000 characters including spaces, with at least one non-whitespace character. Preserve accepted text, including Unicode and surrounding spaces. No default values.
- These are protocol size limits for a single bounded reply. They do not grant an execution budget. The document cap applies even if individual fields fit.
- JSON arrays become immutable tuples. JSON-mode model dumps must preserve the original valid decoded structure and ordering. A plan can have several roots, isolated nodes, forward references and shared prerequisites. Array position never implies a prerequisite.

**Valid authentication feature fixture.** The review step deliberately appears first. The prerequisite list deliberately differs from declaration order.

```json
{
  "steps": [
    {"step_id":"review","instruction":"Review sign-in behavior and test evidence.","depends_on":["tests","implement"]},
    {"step_id":"spec","instruction":"Define the authentication contract.","depends_on":[]},
    {"step_id":"implement","instruction":"Implement sign-in against the contract.","depends_on":["spec"]},
    {"step_id":"tests","instruction":"Write sign-in tests from the contract.","depends_on":["spec"]}
  ]
}
```

The schema must expose both closed object shapes, required properties, array item types and bounds, ID syntax and string lengths. Follow local references in tests. Document that text semantics, decoded key uniqueness, document size, step ID uniqueness, valid references and cycle checks require runtime validation. Do not claim the generated schema alone enforces the complete contract.

## 12. Dependencies and integration requirements

The inspected repository pins uv 0.14.0, managed CPython 3.11.18 and uv_build 0.12.5. Project Python support stays >=3.11. The lock resolves Pydantic 2.14.4, pydantic-core 2.50.5, Ruff 0.17.8 and basedpyright 1.40.3. Use only the existing environment, Python standard library and Pydantic. No new dependencies, migrations, lock changes, workflow changes, secrets, configuration, network calls in tests or external services.

The new source and test paths already fall under the current lint, format, type and test discovery settings. No CI edits or new check commands. The parser is additive. If rollback is needed, Dan controls removal or reversion of the two new Python files together and retains documentation history.

## 13. Error handling requirements

| Condition | Required behavior |
|---|---|
| Missing or extra parser arguments | Native Python TypeError. Do not depend on interpreter-specific wording. |
| Supplied non-string, str subclass, oversized input, malformed JSON, non-object root, duplicate decoded keys, invalid numeric constants or excessive nesting | Reject using the existing transport boundary. No repair or second decoding pass. |
| Wrong shape, scalar type, field bounds, unknown keys or graph invariant failure | Reject the entire document. Use fixed validation messages without interpolating values. Never return a partial plan. |
| Public parse failure | Catch expected ValueError subclasses, including Pydantic validation errors, and RecursionError only around decoding and validation. Raise exact built-in ValueError with args ("Invalid execution plan",) and suppress underlying diagnostic display. |
| Direct typed model validation | Normal Pydantic ValidationError on invalid model data. Never log or publish these internal diagnostics. Graph rules must also apply through ordinary ExecutionPlan.model_validate. |
| Unexpected internal failure | Propagate. Do not catch broad Exception or BaseException. No retry, external work, error cache or fabricated blocked decision. |

The error contract concerns public exception text, repr and standard formatted traceback without locals. It is not a guarantee about memory inspection. After a rejected call the next valid call must succeed independently.

## 14. Security requirements

Treat plans, step names and instructions as untrusted data. Reject extra fields such as run_id, project_id, task_id, agent_id, role, grants, approved, status, handlers and tool calls at either object level. Keep assignment identity and authority outside model output. Only the trusted application chooses the run and permission source.

Do not execute embedded instructions, request grants, disclose a plan in logs, pass data to a provider or evaluate code. A structurally valid plan supplies no authorization, safety assessment or completion evidence. The bound context is a test dependency only. Use synthetic data and no credentials.

## 15. Testing instructions

**The coding agent writes tests. Dan runs all checks.** Create exactly 18 discoverable unittest methods named test_l01_… through test_l18_… in ExecutionPlanTests. Use subTest for variants, real objects and independent expected values. No test-only production hooks. For all negative parser cases assert the exact fixed exception class and args, no returned plan and no external side effects. Use real JSON text for duplicate keys and invalid constants. For ordinary cases use JSON encoding of simple fixtures.

| ID · criterion | Setup and steps | Expected observation |
|---|---|---|
| L01 · A | Parse one root with step_id A, a one-character instruction and empty depends_on. Inspect types and JSON-mode dump. | Exact ExecutionPlan and PlanStep, tuple collections, empty prerequisites and identical decoded data. |
| L02 · A,B | Parse Section 11’s four-step fixture. Inspect the IDs and both review prerequisites in sequence. | Accept the forward references and diamond. Preserve review, spec, implement, tests and the supplied prerequisite order. No sorting. |
| L03 · A,B | Parse separate components with roots A and a, an isolated step and a child referencing only a. Include a padded Unicode instruction. | Preserve independent components, exact case and text. No implicit edge or normalization. |
| L04 · A,C | Pass missing steps, empty steps, scalar or object steps, null and non-object members. Remove each required step field separately. Try null, numeric, bool, string and object as depends_on. | All rejected. Omitted depends_on never becomes an empty list. |
| L05 · A | Test IDs of lengths 1, 64 and 65. Include valid hyphen and underscore after a letter. Try leading digit, punctuation, whitespace, trailing newline, non-ASCII, empty and non-string values for IDs and references. | Valid boundaries accepted. Invalid syntax and types rejected. Check reference syntax by direct PlanStep validation as well. |
| L06 · A | Exercise instruction lengths 1, 2000 and 2001, blank Unicode whitespace, empty, null, number, bool, object and list. Use multibyte text and surrounding whitespace. | Valid boundaries preserved verbatim. Invalid types and blank text fail. |
| L07 · A,B | Build 128 short steps with the last depending on the preceding 127 IDs. Then add a 129th step. Separately pass 128 prerequisites to a step model. Keep JSON below the shared cap. | Accept the maximal valid structure. Reject each excess. No timing-based assertion. |
| L08 · B | Submit duplicate IDs with identical and conflicting instructions. Then submit a step repeating one valid prerequisite. | Reject all. No last-write-wins behavior or silent deduplication. |
| L09 · B | Use an unknown prerequisite, a case-only mismatch and a missing ID alongside valid references. Then add the missing declaration at the end. | Reject each incomplete graph. Accept the fully resolved forward reference. |
| L10 · B | Test a self-edge, two-node cycle and three-node cycle. Repeat one cycle via ordinary direct ExecutionPlan.model_validate. | Parser rejects each. Direct validation raises ValidationError. No partially usable graph. |
| L11 · B | Put a two-node cycle beside a valid independent root and chain. Then remove one cyclic edge and retry. | Reject the entire first graph. Accept the corrected structure without stale state. |
| L12 · C | Exercise wrong response types including a str subclass, empty, fenced, truncated and joined documents, non-object roots, excessive nesting and NaN, Infinity and overflowing exponent tokens. Also test missing and extra call arguments. | Fixed parser errors for invalid data. Native TypeError only for call binding. |
| L13 · C | Supply repeated steps keys, repeated step_id keys and escaped-equivalent nested keys. Pad a valid multilingual reply to 65,536 then 65,537 characters. | Duplicates rejected before value loss. Exact character cap passes. One over fails. |
| L14 · C,D | Put a private sentinel in a syntax failure and in an invalid reference. Check str, repr and ordinary formatted traceback without locals, then parse a valid reply. | No sentinel, decoded value or underlying validation traceback displayed. Clean recovery. Keep the sentinel outside the call-site source line. |
| L15 · A,D | Attempt to change step_id, steps, instruction and depends_on normally, and change a tuple item. Mutate a JSON dump. Parse another plan reusing the same IDs with different text. | Frozen assignments fail with Pydantic ValidationError, tuple item assignment with TypeError. Neither dump edits nor later calls affect the first plan. |
| L16 · A,D | Inspect the validation schema via local references. Check exact keys, limits, required arrays, closed objects and ID constraints. Mutate a nested schema property and generate again. | Schema matches Section 11. No implementation-specific definition names assumed. The new schema is unaffected. |
| L17 · C,D | Add control fields to the root and step separately. Try Task 04 tool, final and blocked documents and a legacy tool envelope as plans. Pass a valid plan to parse_agent_decision. | All cross-format inputs rejected. The existing decision parser still reports Invalid agent decision. No dispatch. |
| L18 · B,D | Construct real AgentExecutionContext values r1 and r2 for planning.planner with distinct synthetic project/task IDs, authentication objectives, assignment text, empty facts, window 100 and reserve 20. Supply a recording permission reader. Pair each run in the fixture with an independently parsed plan using the same step IDs and different instructions. Include apparent permission commands as text. | Contexts and plans remain distinct. Instructions survive as data. No scope metadata in plan dumps, no permission reads, no handler, no run_turn or model invocation. |

Use narrow, typed negative-fixture boundaries consistent with the current tests. Never use suppression directives. Inspect that no runtime imports, graph scheduling calls, caches or writes were introduced. No authentication, database, network or asynchronous execution is added. Immutable results, repeated calls and independent contexts cover isolation. Bounds and linear graph inspection cover performance without a benchmark.
### Dan’s verification handoff

Provide the verified root, HEAD, Git blob fingerprints of both new Python files and the reviewed diff. Dan runs from the Moonlight root in WSL with Bash, uv 0.14.0 on PATH and access to locked package sources. The script selects managed Python 3.11.18 and synchronizes the locked dev environment. No extra script arguments.

**Mandatory acceptance command**

```bash
./scripts/check.sh
echo $?
```

Require successful setup and **all four phases**. Ruff lint and Ruff format check must pass over src, tests and scripts. Basedpyright must pass with zero errors and warnings. The test phase must use the existing scripts/run_tests.py. Require summary “4 passed, 0 failed” and overall exit 0. On the inspected baseline expect 178 existing methods plus 18 new ones, **196 discovered and 196 run**, with zero failures, errors, skips, expected failures, unexpected successes and discovery errors. Reconcile any count change against the actual test IDs. No hard-coded change to discovery.

**Focused diagnosis for Dan** after the environment is synchronized, if needed. The required verbose full run already lists the new methods.

```bash
uv run --no-sync python -m unittest -v tests.protocol.test_execution_plan
echo $?
```

Expect all 18 focused methods and exit 0. A focused run cannot replace the full command. The existing GitHub Actions job “Moonlight checks” runs the same script on pull requests and pushes to main. Require passing applicable checks for the reviewed candidate. Match the recorded checkout SHA, including a PR merge SHA where relevant. Collect applicable workflow links and results. No extra triggers, workflow edits or separate CI-01 acceptance exercise.

Request actual IDs, versions, per-phase exits, overall exit, counts, warnings and sanitized failures. Disclose local-only changes. If Dan approves formatting and Ruff is installed and configured, only format the two new files with the existing no-sync formatter. Refresh fingerprints and all affected evidence after any edits. Never run checks, tests, CI or automated verification scripts as an agent. Say **Awaiting Dan’s test results** and stop.

## 16. Expected results and gains

A caller can submit the authentication decomposition and receive four typed, ordered steps with validated prerequisites. Removing the spec declaration or introducing a circular relationship rejects the entire plan before any action. The existing decision parser, permission model, tool turn and CI remain unchanged. The resulting plan can support future dependency evaluation without requiring the consumer to repair malformed input. No live planning quality or end-to-end execution is claimed.

## 17. Acceptance criteria

| ID | Pass condition | Required evidence |
|---|---|---|
| A | Strict step and plan schemas, exact limits, immutable collections, preserved order and clean schema regeneration | L01–L07, L15–L16 and field inspection |
| B | All references resolve exactly. No duplicates, self-links or cycles, including disconnected graphs. Valid forward references pass. | L02–L03, L07–L11, L18 and graph inspection |
| C | Shared bounded decoder, safe errors and rejection of extra fields and incompatible documents | L04, L12–L14, L17 and parser inspection |
| D | Context isolation, no side effects, no implicit authority or scheduling, existing decisions preserved | L14–L18 and dependency review |
| E | Approved paths and gates, no regressions, all current checks passed on matching code | Reviewed files and fingerprints, Dan’s full check output, applicable CI evidence and prior test IDs |

## 18. Completion checklist

- [ ] Confirm Dan’s contract approval and separate authorization covering the latest understanding report before implementation.
- [ ] Review staged, unstaged and untracked files. Account for all paths and approved deviations. Preserve existing work and confirm only the two listed Python files were added for implementation.
- [ ] Map A–E to inspection and Dan’s evidence separately. Require the current scripts/check.sh to pass. Never substitute focused tests, CI-01 approval, stale evidence or a historical run.
- [ ] First create `docs/implementation/module-02/task-05/task_completed_summary.md` after reviewing Dan’s results or identifying a concrete blocker. Record objective, implementation, file actions and purposes, approvals, revision and fingerprints, commands, checks, counts, exits, warnings, edge cases, security, regressions, deviations with reasons and approvals, limitations, known issues, unverified behavior and debt.
- [ ] Select one status. COMPLETED requires all mandatory criteria. COMPLETED WITH KNOWN ISSUES permits only documented nonblocking issues with mandatory checks passed. BLOCKED covers missing evidence or unresolved dependencies. FAILED covers established required failures. A missing, cancelled or skipped required check rules out both completion statuses.
- [ ] At report handoff, request Dan’s separate authorization for both module documents as a decision to be made after independent review and acceptance. Stop. Do not update either document yet.
- [ ] Only after planner review, Dan’s explicit Task 05 acceptance and Dan’s explicit authorization of both updates may the coding agent update `docs/implementation/module-02/checklist.md` and `docs/implementation/module-02/checklist_completion_summary.md`. Permission to document alone never establishes acceptance.
- [ ] If either record omits earlier work, inspect Section 18 of the relevant contracts under `docs/implementation/module-02/task-01/task.md`, `docs/implementation/module-02/task-02/task.md`, `docs/implementation/module-02/task-03/task.md` and `docs/implementation/module-02/task-04/task.md`. Cross-reference each sibling task_completed_summary.md and evidence of Dan’s approvals and acceptance. For missing or conflicting evidence, identify the gap and ask Dan before recording any affected outcome.
- [ ] Preserve existing decisions, historical paths and locked order. Append verified outcomes, status, test evidence, separate approval history and review decisions to both records. Follow current AGENTS.md for authorized documentation ownership. Do not change the module count or record a planner review for CI-01.
- [ ] Stop after the authorized updates. No later task, module closeout or automatic progression.

## 19. Known constraints and assumptions

The locked requirement specifies structured steps and prerequisites with rejection of invalid references and cycles. The exact field names, ID grammar, limits, immutable representation, independent plan envelope and standard-library cycle check are proposed design choices for Dan’s contract approval.

Task 05 validates a supplied decomposition. It cannot verify feasibility, assignment ownership, step quality or authorization. The caller must retain trusted context. No plan generation service or runtime connection is assumed. The current record’s earlier flat file paths are historical. Current source and test locations govern this assignment. Stop and seek Dan’s direction if the local checkout already contains a competing implementation, the required checks differ materially or an additional path is needed.

