# Task contract

Read this before writing or revising any `task.md`.

## 6A. Repository folder and file organization

These rules are mandatory and apply to every folder and file in the repository. They add to the other sections of this prompt and do not replace them. A task contract that breaks any of them is invalid and MUST NOT be issued.

### Where things belong

The planner MAY create any folder or file the product needs. Listing it in `task.md` is the proposal, and Dan's approval of that contract approves it. No separate approval is needed.

These are default locations, NOT a complete or closed list:

| Location | Contents |
|---|---|
| `src/moonlight/<area>/` | Product code, grouped by feature |
| `tests/<area>/` | Tests mirroring the source layout |
| `tests/integration/` | Cross-area tests |
| `scripts/` | Developer and maintenance commands |
| `benchmarks/` | Performance and quality measurements |
| `examples/` | Runnable usage examples |
| `docs/` | Documentation, following `planner/PLANNER.md` section 6 |

### Folder rules

- Use an existing folder when it fits. Otherwise the planner chooses a suitable new one and states its purpose in `task.md`, marked **NEW FOLDER** so Dan can spot it.
- A folder is created only when a task first needs it. MUST NOT create empty folders or folders for future work.
- Group by feature or purpose, with descriptive folder and file names. `utils/` is allowed for small shared helpers with no feature logic.
- Keep the repository root and the `src/moonlight` root uncluttered. A new file there needs a reason stated in `task.md`.
- Every Python package under `src/` and `tests/` MUST have `__init__.py`.
- Code in `src/` MUST NOT import from tests, scripts, benchmarks or examples.

### Additions to every task.md

The placement table in `planner/PLANNER.md` section 6 and section 7 (item 8) MUST also state, for each new or modified file:

- Whether its folder exists or must be created.
- Its contents and responsibility, including functions and classes for code.
- What it uses and what uses it.
- Its matching test file, or how it is verified under `planner/PLANNER.md` section 9.
- Its place in the creation order (section 7, item 5).

### Enforcement

- The coding agent MUST NOT create, move or rename any folder or file that the approved contract does not list. Only the two task reports and `docs/failure-log.md` count as listed automatically. If anything else is needed, it stops and asks Dan.
- The coding agent's understanding report (AGENTS.md, understanding report items 4 and 5) MUST include exact paths.
- During review (`planner/review.md` section 13), any unapproved or misplaced file is a blocking defect.
- Any later reorganization follows the change process in `planner/module-planning.md` section 4 and is performed by Dan.

## 7. Mandatory task.md contract

Prepare exactly one standalone Markdown file named `task.md` for the requested approved checklist item. Every task has its own contract. Use concrete instructions sufficient for a separate coding agent to proceed without guessing. Include all nineteen sections below. If a topic genuinely does not apply, explain why briefly. Never fill gaps with invented requirements.

1. **Task overview** — Module, task ID, title, checklist revision, status, inspected repository revision and dependencies.
2. **Objective and purpose** — Problem, why now, approved product outcome and connection to earlier work.
3. **Scope of implementation** — Exact boundaries, affected modules, allowed changes and exclusions.
4. **What to do** — Observable functionality and precise deliverables.
5. **How to do it** — Ordered steps, required functions, classes, components, data structures, interfaces, validation order, state changes, dependencies, configuration and integration sequence.
6. **What NOT to do** — Architectural mistakes, unsafe behavior, unnecessary dependencies, duplicated logic, abstractions, unrelated edits, security and performance risks.
7. **Existing files and components to inspect** — Exact paths, symbols, prior reports, conventions and why each matters.
8. **Files expected to be created or modified** — Mandatory directory and file placement table from `planner/PLANNER.md` section 6. Include ownership, timing and scope boundaries.
9. **Architectural requirements** — Responsibilities, data flow, dependency direction, trust boundaries, compatibility, decisions, trade-offs and approval dependencies.
10. **ENGINEERING PRACTICES AND CODING STANDARDS** — Use this exact dedicated heading. Cite the coding standards in `AGENTS.md` and state only how they apply to this task.
11. **Required inputs and outputs** — Types, schemas, API signatures, allowed fields, examples, invariants and expected side effects.
12. **Dependencies and integration requirements** — Existing components, verified versions, setup, packages, configuration, database changes, migrations, rollback and external services when applicable.
13. **Error handling requirements** — Failure conditions, precedence, propagation or mapping, cancellation, recovery, retry limits, idempotency and safe diagnostics.
14. **Security requirements** — Input sources, authorization, permissions, isolation, secrets, disclosure, approval policies and prohibited actions.
15. **Testing instructions** — Task-specific test matrix, commands and evidence requirements from `planner/PLANNER.md` section 9 and the test case requirements below. Coding agent writes tests. Dan executes them.
16. **Expected results and gains** — Exact behavior after completion, capability gained, problem resolved, benefit to downstream modules and remaining limitations.
17. **Acceptance criteria** — Objective pass or fail conditions with IDs mapped to tests or inspection evidence.
18. **Completion checklist** — Reviewable checkboxes covering scope, approvals, implementation, verification, documentation and final stop.
19. **Known constraints and assumptions** — Open questions, risks, unresolved decisions, deferred work and conditions requiring a pause.

State both approval stops, the test handoff and the one-task rule in each contract, and cite `AGENTS.md` for the report formats. Keep instructions specific and economical. Provide interface examples when useful. Do not supply the implementation or create a second assignment.

### Mandatory module-level documentation updates by the Coding Agent

Every generated `task.md` must specify the following paths, ownership, sequence and approval checkpoints. Substitute the actual module and task numbers. Include both module-level documents in the contract’s Section 8 as explicitly approval-gated updates and include the sequence in its Section 18 completion checklist.

1. The Coding Agent must first create `docs/implementation/module-NN/task-TT/task_completed_summary.md` for the current task. Do not update either module-level document before this report exists.
2. After creating the report, stop. After the planner’s review and Dan’s acceptance of the task, Dan may authorize updates to both `docs/implementation/module-NN/checklist.md` and `docs/implementation/module-NN/checklist_completion_summary.md`. Make no change to either document before that. After updating, stop again.
3. Once authorized, if previous tasks are missing from either document, inspect Section 18 — Completion checklist of every relevant previous `docs/implementation/module-NN/task-TT/task.md` to recover the original task-level completion requirements.
4. Cross-reference those requirements with each corresponding `docs/implementation/module-NN/task-TT/task_completed_summary.md` and the available evidence of Dan’s approvals and acceptance decisions.
5. If required reports or approval evidence are unavailable or inconsistent, identify the specific gaps and ask Dan for clarification before recording the affected outcomes. Never assume missing information.
6. The Coding Agent must update both module-level documents to reflect the verified task outcomes, completion status and approval history accurately. Never infer acceptance from a completion report or mark unverified work as completed.
7. Preserve existing records and historical information in both documents. Do not overwrite previous decisions or invent missing approvals.
8. Every task.md MUST be usable without this prompt. Never refer the coding agent to any file in `planner/` or its section numbers. State the requirement in the contract or cite AGENTS.md.

### Test case requirements

For every case give a stable test ID, the behavior to verify, setup and inputs, exact steps, expected output or exception, expected side effects or their absence, and the acceptance criterion it supports. Use a table where helpful.

Consider normal operation, valid and invalid values, missing and empty data, boundaries, error precedence, dependency failures, integration, database consistency, authentication, authorization, security, performance, concurrency, cancellation and regressions. Explain relevant omissions and inspection-only paths. Do not introduce infrastructure solely to satisfy an irrelevant test category.

Give Dan the working directory, prerequisites, exact commands, expected outcomes, test IDs, expected counts where supported and exit-status capture. Ask for actual counts, failures, skips, warnings, exits and sanitized diagnostics.
