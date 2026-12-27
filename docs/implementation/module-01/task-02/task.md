# Moonlight · Module 01 · Task 02 of 08
# Generate the create_task argument JSON Schema

**Review state — awaiting Dan’s approval.** This is a planning contract. It grants no implementation authority. Follow the root AGENTS.md and work on this task alone.

## 1. Task overview

Module 01 covers LLM basics for agents. Task 01 defined the runtime validator for proposed task creation. Task 02 exposes its input structure to future tool consumers as a JSON-compatible Python dictionary. The first consumer will be the tool registry in a later task.

## 2. Objective and purpose

Give consumers one stable Moonlight function for obtaining the current argument schema. A hand-maintained schema would duplicate field names, length constraints and vocabulary. Deriving it from the model keeps those declarations together and prevents a stale copy from reaching a model adapter.

## 3. Scope of implementation

One synchronous function beside the existing model, a focused unittest module and two task records written at their designated stages. Preserve Task 01 behavior. No tool registration, execution, provider integration or changes to the validation rules.

## 4. What to do

Expose `create_task_args_json_schema() -> dict[str, Any]` from `moonlight.schemas`. Return a fresh validation-mode JSON Schema on each call. The returned dictionary describes the argument object. It takes no task values and creates no business entities.

Document two guarantees in the function docstring. Callers may modify their copy without affecting later calls. Incoming arguments must still pass CreateTaskArgs.model_validate, including the custom blank-text check.

## 5. How to do it

1. After Dan approves this specification, inspect section 7 and the working tree read-only. Write only the short understanding report described in section 8. **End the turn and wait for Dan’s explicit approval of that summary.**
2. After approval, recheck the relevant files for changes. If a schema export already exists or an interface conflicts with this plan, report it before changing the design.
3. Extend the existing typing import with Any. Define the public function immediately after CreateTaskArgs, at module level. Call `CreateTaskArgs.model_json_schema(mode="validation")` inside the function and return the dictionary directly. Preserve Pydantic’s generated annotations and keys. Do not mutate the result before returning it.
4. Write the independent tests in section 15. Inspect the scoped diff and new files. Give Dan the commands and expected outcomes, then wait for his evidence. Do not run the tests.
5. Review results against the exact submitted changes. Record completion or a blocker as specified in section 18. Stop.

## 6. What NOT to do

- Do not duplicate fields in a production dictionary, export a static JSON file, serialize a sample instance or return a JSON string.
- Do not add a tool name, description wrapper, provider-specific strict flag or registration side effect. A provider’s accepted JSON Schema subset is a future integration concern.
- Do not introduce a generator class, base model, cache, shared mutable global, generic registry or extra package. Avoid unnecessary copies and JSON encode/decode work in the production path.
- Do not modify Task 01 validators to force parity with JSON Schema. Never accept input solely because it matches the published schema.
- Do not change dependencies, the CLI, prior reports, unrelated files or Git state. Do not create branches, stage, commit, push or open PRs.

## 7. Existing files and components to inspect

Planning baseline — [main at 589ac0f](https://github.com/danishshaikh06/Moonlight/tree/589ac0f285821e6d3788add23daacdce15b9300f). Inspect the actual checkout again before implementation.

| Repository path | Relevance |
|---|---|
| AGENTS.md | Read the approval, testing, evidence and change-control rules. Check for applicable nested instructions. |
| docs/implementation/module-01/task-01/ | Read the contract, understanding report and completion report. Task 01 reports COMPLETED with T01–T12 passing. The four recorded implementation file hashes match this baseline. |
| src/moonlight/schemas.py | Reuse CreateTaskArgs and inspect reject_blank_text. The reviewed file contains no export helper. |
| src/moonlight/__init__.py | Preserve the existing CLI and silent imports. |
| tests/test_create_task_args.py | Reuse testing conventions. Preserve its 12 regression tests unchanged. |
| .python-version, pyproject.toml, uv.lock | Python 3.11, uv_build, Pydantic >=2,<3 locked at 2.14.4 and pydantic-core 2.50.5. No new dependency needed. |

## 8. Files expected to be created or modified

### Directory and file placement

Paths start at the Moonlight repository root. Only the task-02 directory is new. Dan places the planner’s file there before handoff. The coding agent must not create empty future records.

```text
Moonlight/                                      [existing repository root]
├── AGENTS.md                                   [read only]
├── docs/                                       [existing]
│   └── implementation/                         [existing]
│       └── module-01/                          [existing]
│           ├── task-01/                        [preserve all records]
│           └── task-02/                        [new directory, Dan]
│               ├── task.md                     [planner, Dan places here]
│               ├── task_summary.md             [new, coding agent before approval]
│               └── task_completed_summary.md   [new, coding agent at closeout]
├── src/                                        [existing]
│   └── moonlight/                              [existing]
│       └── schemas.py                          [modify after approval]
└── tests/                                      [existing]
    ├── test_create_task_args.py                [read only]
    └── test_create_task_args_json_schema.py    [create after approval]
```

No other files or directories are authorized for modification. No deletions.

**Understanding report** — In eleven short bullets cover objective, functionality, approach, files to modify, files to create, engineering practices, exclusions, tests for Dan, expected outcomes, uncertainties and proposed deviations. Explicitly acknowledge the blank-text limitation. End with “Awaiting Dan’s approval to implement this task.” If corrected, revise only the summary and stop again.

## 9. Architectural requirements

Keep schema generation in the same small module as the argument model. The helper gives consumers a named function with a fixed validation mode and fresh results. Direct Pydantic calls in every consumer would spread this choice across future adapters. Avoid introducing a general abstraction for a single tool. Tests must compare the public result to the model and also assert concrete requirements independently.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Keep one focused, readable function. Use the existing model as the sole production definition. Introduce no speculative abstractions or configuration.
- **Architecture.** Keep imports explicit and one-way. Preserve the src layout, separate schema generation from execution, and avoid coupling to agents or providers.
- **Code quality.** Use the specified name, return annotation and concise docstring. Use descriptive test names and meaningful fixture values. Avoid unused code, unexplained constants and comments that repeat statements.
- **Maintainability.** Follow current project conventions. Explain limitations where callers see them. Do not optimize without evidence or reformat unrelated code.
- **Security.** Keep credentials and runtime data out of schema metadata. Validate untrusted inputs separately and retain least-privilege server-side authorization for future actions.
- **Testing.** Exercise real generation, failure behavior, caller mutation and the public import boundary. Never mock away the behavior under test, weaken assertions or rewrite existing tests to hide failures.
- **Change control.** Inspect first, preserve existing functionality and user edits, and explain proposed changes to scope or architecture. Obtain approval before deviating.

## 11. Required inputs and outputs

Public import — `from moonlight.schemas import create_task_args_json_schema`. Zero positional or keyword inputs. Return a plain dictionary with JSON-compatible nested values. Each call must be independent, including nested lists and dictionaries.

| Schema location | Expected value |
|---|---|
| type | object |
| additionalProperties | false |
| required | Exactly title, description, department and priority, once each |
| properties | Exactly the same four keys |
| properties.title | string, minLength 5, maxLength 120 |
| properties.description | string, minLength 20, maxLength 4000 |
| properties.department | string, enum containing exactly planning, engineering, quality, delivery, intelligence |
| properties.priority | string, enum containing exactly low, normal, high, critical |

No field has a default or accepts null. Preserve generated descriptive metadata such as the root title. The root title is distinct from properties.title. Ordering, indentation and display labels are outside the contract.

## 12. Dependencies and integration requirements

Use the locked Pydantic v2 dependency and Python standard library only. No environment settings, credentials, API endpoints, storage, migrations, network calls or dependency updates. Consumers receive a dictionary suitable for a future tool’s parameters field. Provider compatibility is unverified and outside this task.

Official reference — [Pydantic JSON Schema generation and modes](https://docs.pydantic.dev/latest/concepts/json_schema/). The validation mode describes accepted inputs. Instance serialization describes a particular instance and would solve a different problem.

## 13. Error handling requirements

Let generation errors propagate unchanged so the caller can stop registration. Never return an empty dictionary, stale fallback, null or a partial schema on failure. No retry loop, broad catch or logging of raw internals. Unexpected arguments must raise Python’s normal TypeError. Invalid proposed task data continues to raise Pydantic ValidationError at the existing runtime boundary.

## 14. Security requirements

Never include credentials, execution identities, permissions, project IDs or private examples. Preserve the closed property set and forbidden extras. Exporting a schema grants no authority. A consumer must still validate model-produced input and independently authorize any future execution. Document that length bounds alone cannot establish nonblank text.

## 15. Testing instructions

**Coding agent writes test code only. Dan runs all tests.** Use unittest with a fresh real export per test. Implement one discoverable method per ID, using subtests where needed.

| ID and purpose | How to test | Expected result |
|---|---|---|
| S01 Public interface | Import the helper from moonlight.schemas and call it without arguments. Try one positional payload and an unexpected keyword separately. | First call returns a dictionary. Both invalid calls raise TypeError. |
| S02 Model alignment | Compare the helper result with a fresh real CreateTaskArgs.model_json_schema call in validation mode. | Dictionaries are equal, including generated metadata. |
| S03 Closed object | Inspect type, additionalProperties, required and properties. Compare required elements with assertCountEqual and property names with the exact set in section 11. | Object, false, four mandatory unique names and no extra fields. |
| S04 Text bounds | Inspect both text properties independently using subtests. | Both are strings with the exact inclusive bounds in section 11. |
| S05 Exact categories | Check the type and enum of each categorical field using explicit expected values and order-insensitive comparisons that preserve multiplicity. | Five departments, four priorities, no missing or duplicate values. |
| S06 Required non-null values | Inspect each property’s type, default and alternatives. | Each has string type, no default and no nullable option. |
| S07 JSON transport | Serialize with json.dumps using allow_nan=False, then decode with json.loads. | Round trip equals the original dictionary with no custom encoder. |
| S08 Mutation isolation | Keep a pristine deep copy. Change a returned title bound, remove a required name and append a bogus priority. Call again. | New output equals the pristine copy. Changes never leak into later exports. |
| S09 Runtime boundary | Build an otherwise valid payload with a five-space title, a 20-character nonblank description, engineering and normal. Compare title length with exported bounds, then call the real model validator. | Length falls within bounds. ValidationError identifies title. Do not claim a complete JSON Schema evaluation from this check. |
| S10 Generation failure | Only in this test, temporarily patch CreateTaskArgs.model_json_schema to raise a known RuntimeError instance. Call the helper, then exit the patch and call again. | Same exception instance reaches the caller. Normal generation resumes afterward. |

**Commands for Dan** — Run from the repository root using the existing uv project. The second command includes the first suite.

```bash
uv run --locked python -m unittest discover -s tests -p 'test_create_task_args_json_schema.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_create_task_args*.py' -v
echo $?
```

At this baseline expect 10 focused and 22 combined tests, each run exiting zero with no failures, errors or required skips. Do not add the two counts together. Record the Python version, revision plus any working diff, commands, results and relevant sanitized output. Investigate unexpected discovery counts. No database, authentication, network or concurrent execution path exists here. S08 tests shared-state risk. Inspect the helper for unnecessary work instead of inventing a timing threshold.

## 16. Expected results and gains

Future registry code can retrieve machine-readable argument constraints without maintaining a duplicate specification. Callers can safely adapt their own copy. A missing or broken generator cannot silently produce an unrestricted schema. Task 01 remains authoritative for runtime acceptance.

## 17. Acceptance criteria

1. The specified public function returns the complete validation schema and a fresh nested structure on every call.
2. All properties, bounds, categories and rejection behavior match sections 11–14.
3. The scoped diff preserves CreateTaskArgs, the CLI, prior tests, dependencies and earlier records. No provider or execution behavior is introduced.
4. Dan’s evidence covers S01–S10 and T01–T12 on the reviewed changes with both commands successful.
5. Both coding-agent reports exist at their proper stages. The implementation approval is recorded.

## 18. Completion checklist

- [ ] Dan approved the contract, reviewed the understanding report and separately authorized implementation.
- [ ] The agent inspected the local baseline and reviewed every changed or new file against section 8.
- [ ] The public API and limitations are documented. Test IDs map to real test methods.
- [ ] Dan’s results match the submitted changes. Record outstanding evidence honestly.
- [ ] In the completion report describe what was implemented, how it works, each created, changed or deleted file and purpose, criteria evidence, edge cases, security and regression results.
- [ ] Include deviations, rationale and approval, bugs, limitations, unverified behavior and technical debt. Use one status from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required evidence precludes completion. Use BLOCKED if a report is needed before evidence arrives.
- [ ] Stop after the report. Do not start Task 03 or prepare checklist closeout.

## 19. Known constraints and assumptions

The helper name and placement are proposed for Dan’s review. The existing project has one argument model and no registry. This task makes no promise that every provider accepts the generated schema unchanged or that generated keywords represent every Python validator. If the checkout differs materially, document that in the understanding report before coding. Only Dan authorizes the next assignment.
