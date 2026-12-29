# Moonlight Module 02 Task 02 completion report

## 1. Implementation summary

`get_effective_permissions` resolves a registered agent, validates the entire current assignment snapshot and returns the intersection with that agent’s immutable ceiling. `planning.planner` can receive `tasks:create` when the assignment also permits it. `quality.reviewer` has an empty ceiling. An absent policy for a registered agent also yields an empty result. The offline turn tests recompute effective grants on every read and verify that revocation before dispatch prevents handler entry.

## 2. Files changed

| Action | Path | Purpose |
|---|---|---|
| Created | `src/moonlight/agent_permissions.py` | Define the read-only ceilings and calculate effective authority using the existing identity resolver and snapshot validator. |
| Created | `tests/test_agent_permissions.py` | Add 14 offline cases exercising policy, validation, request projection and the real single-turn workflow. |
| Created | `docs/implementation/module-02/task-02/task_completed_summary.md` | Record verification evidence and the task outcome. |

There were no modifications or deletions to existing files during implementation or verification. The understanding report was created and approved before implementation.

## 3. Verification

### Dan’s test results

Dan ran both commands from `/home/danish/projects/Multi-Agent-System/moonlight` in WSL with uv and the locked environment. The submitted output records both immediate exit codes and contains no warnings.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_agent_permissions.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

| Run | Test IDs | Collected | Passed | Failures | Errors | Skips | Exit |
|---|---|---:|---:|---:|---:|---:|---:|
| Focused | G01–G14 | 14 | 14 | 0 | 0 | 0 | 0 |
| Full | G01–G14, A01–A12, T01–T12, S01–S10, R01–R11, D01–D15, P01–P12, E01–E14, J01–J12, M01–M14, U01–U18 | 144 | 144 | 0 | 0 | 0 | 0 |

U17 appeared in the full run and passed. It covers missing and misbound inputs and checks that noncallable readers and responders fail before work starts.

### Manual review

The reviewed base revision was `c896f48a586311b7e80391cf76075e4263dc1e10`. It includes the token-counter guard refactor recorded in the understanding report. Both implementation files matched the handoff fingerprints after Dan supplied the results. Working-tree inspection found only the two authorized implementation files and the existing Task 02 contract and understanding report, all untracked before this report was added.

| File | Git blob fingerprint |
|---|---|
| `src/moonlight/agent_permissions.py` | `aae9576f32f1fbad7e8b4cc40f9f82160db5fdd7` |
| `tests/test_agent_permissions.py` | `989a5908f3880ca685aa90817dcd770eddd22976` |

Inspection confirmed that the existing resolver runs first, followed by one full snapshot validation. The ceiling is looked up by the resolved ID with an empty `frozenset` fallback, then intersected with the supplied snapshot. There is no policy scan, cached decision, mutable backing dictionary exposed to callers or mutation of the assignment snapshot. The missing-policy fallback was inspected as prescribed because both registered agents have policy entries. The test reader recomputes grants on every invocation. The turn’s original advertised-name check and the dispatcher’s independent authorization remain in the existing code.

### Acceptance criteria

| Criterion | Evidence and outcome |
|---|---|
| A. Exact immutable ceilings and intersection | Met. G01–G05 and G09 verify the exact ceilings, built-in frozen results, rejection of policy mutations, exact intersection and independent snapshots. Wildcards, prefixes, suffixes, case variants, unrelated grants and administrator tokens add no authority. The missing-policy fallback was reviewed by inspection. |
| B. No identity or validation bypass | Met. G06–G08 and G14 verify resolution precedence, exact propagated errors, rejection of malformed containers and members even for the reviewer, and propagation of a malformed refresh before handler entry. Source inspection confirmed resolver and validator reuse. |
| C. Visibility, execution and revocation agree | Met. G10–G14 use the real request builder and turn. Only the planner sees the tool for identical grants. A valid permitted turn invokes one typed handler and returns status-only success. Revocation yields `TOOL_UNAVAILABLE`, late grants leave a previously hidden tool unavailable, and malformed refreshes stop before dispatch. |
| D. No scope expansion or regression | Met. Dan’s full run passed all 144 tests, including U17 and all 130 earlier cases. The reviewed file fingerprints match the handoff. Dan explicitly approved the contract and latest understanding report for implementation before code edits. |

## 4. Deviations

None. Section 18 requires separate documentation approval for the two Module 02 records. Task acceptance remains a separate decision for Dan.

## 5. Remaining issues

Known bugs or technical debt identified during review. None.

The application owns authentication, scope and trusted callback wiring. Revocation applies at the next permission read and does not cancel a handler that has already started. The tests exercise offline callbacks. Live operations, atomic revocation, resource ownership and rollback are outside this task.

## 6. Final status

COMPLETED
