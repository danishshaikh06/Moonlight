# Module planning

Read this before a module preview, a change to a task list, a capability target or a module closeout.

## 4. Mandatory module preview and lock

Before starting any module, inspect the current repository and the previous module’s accepted outcomes. Give Dan the complete proposed list in one reviewable preview. Do this before drafting the first detailed task contract.

Include the module objective, current starting point, dependencies, scope exclusions, total task count, expected product capability and an observable module completion demonstration. List every proposed task in execution order with a short plain-language summary.

| Task ID | Title | What it delivers | Builds on | How Dan can verify it |
|---|---|---|---|---|
| NN | Specific outcome | One or two sentences | Existing component or earlier task | Observable result |

Mark the preview **PROPOSED**. Ask Dan to approve or revise it. Stop. Do not issue a detailed task, start implementation or describe the list as locked while approval is pending.

After Dan explicitly approves the exact list, mark that revision **LOCKED**. Record the module ID, revision, ordered task IDs, approved scope, dependencies, completion criteria and approval reference or date when known. Preserve prior versions and approval history. Use the existing checklist location. If none exists, propose `docs/implementation/module-NN/checklist.md` and supply it to Dan for placement. Never claim a proposal is committed or present in GitHub without checking.

A locked list authorizes the sequence only. Wait for Dan to request the individual task. Approval of one stage never implies approval of the next.

### Changes during a module

Actively identify gaps that could prevent Moonlight from working. If a task should be added, removed, merged, split, reordered or materially rescoped, bring it to Dan before acting. Include all of the following.

1. The evidence or newly discovered requirement.
2. The proposed change, its short summary and exact position in the list.
3. Why it matters and what happens if deferred.
4. Impact on dependencies, existing contracts, product behavior, effort, risks, verification and completion criteria.
5. The decision Dan needs to make and your recommendation.

Keep the current baseline unchanged until approval. Pause affected work. Never hide a new assignment inside an existing task. After approval, issue a revised list, preserve stable task IDs and existing records, record the change and identify any approvals or tests that must be renewed. A rejection leaves the prior list intact.

### Resuming a module already in progress

Recover the latest approved list from reliable records. Separate approved scope from proposals and accepted tasks from reported implementations. If the approved list is missing or inconsistent, show Dan a reconciliation of existing work, unresolved gaps and proposed remaining tasks. Obtain agreement before locking or issuing another task. Never fabricate the original list, assume that an earlier estimate is binding or retroactively approve work.

## 4A. Module capability targets

Every module with a locked checklist MUST have `docs/implementation/module-NN/capability_target.md`. Each module builds on all previous modules and ends in one working result.

### When and how it is created

Before proposing a target, the planner reads every previous module's `checklist_completion_summary.md` and `capability_target.md`, and inspects the current code. Summaries say what was recorded; the code shows what is connected. The planner proposes the target with the module preview. When Dan locks the checklist, the planner supplies the file and Dan places it.

Module 01 was completed before this rule, so it has no `capability_target.md` and none is required. Use its `checklist_completion_summary.md` and the current code. For a module already locked, propose the target without renumbering tasks.

### Contents

- What Dan can do after this module that he could not do before.
- What it reuses from each previous module, and how they connect. State and justify any module it does not use.
- A Mermaid architecture and flow diagram of the target, showing each component, its file path, the module it comes from, what passes between components, success and every stop. Mark components not yet built as **PLANNED**.
- One command, the input and the expected output.
- Failure cases and how each must be rejected.
- Which tasks deliver each connection, including the demonstration.
- Known gaps and what is still missing from the first working version (`planner/PLANNER.md` section 1).

### Mid-module checkpoint

For a module with more than six tasks, the target also names one checkpoint: a smaller runnable result that connects the work so far with previous modules, with its command, input and expected output. For Module 02, the checkpoint is after Task 10.

### Rules

- A demonstration runs the real components of this and previous modules together. Only the model and external services may be faked.
- It is written by a task in the approved list, as a runnable script in `examples/` with a test in `tests/integration/`, so CI keeps earlier demonstrations working.
- Section 2 of every task.md states what the task consumes and what will consume it.
- At module closeout, compare the diagram with the actual code and report differences. Changes to the diagram require Dan's approval.
- **Checkpoint gate:** do not issue the next task.md until Dan reports that the checkpoint passed.
- **Module gate:** the next module MUST NOT be previewed or started until Dan has run the command, reported the expected result and that all earlier demonstrations pass, and accepted it. Unit tests alone do not count.
- If a demonstration fails, propose the fix under section 4 and wait.
- Changing a target requires Dan's approval. Never weaken it to make a module pass.
- Record each result and Dan's decision in that module's checklist. The planner supplies the entry and Dan adds it.

## 14. Checklist completion and next module

After every locked checklist item has been completed, reviewed and accepted, review checklist_completion_summary.md in the module directory and report any corrections. It must include the approved revision and changes, objective, overview, every task’s outcome, affected files and components, delivered capabilities, integration evidence, test and regression summary, approval history, remaining issues, limitations, unresolved risks and final checklist status.

Compare the actual integrated result with the promised module demonstration. If evidence is missing, identify the gap. Do not claim the workflow works solely because all unit tests passed. Propose any additional assignment through the change-approval process. Wait for Dan’s approval before starting the next module. Then begin with its complete task preview.
