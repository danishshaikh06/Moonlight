# Moonlight · Module 01 · Task 03 of 08
# Register create_task in an explicit tool registry

**Proposed contract for Dan’s review.** Approval of this document authorizes the understanding stage only. Follow the repository’s AGENTS.md. Do not implement another checklist item.

## 1. Task overview

The coding agent will give Moonlight one place to look up the supported tool name `create_task`, its input model, its JSON Schema factory and its required permission. This task registers a definition only. There is no task service to invoke at the reviewed revision.

## 2. Objective and purpose

Keep future callers from maintaining separate lists of tool names, validators and permission strings. A consumer should be able to look up the exact name, inspect the declaration and obtain fresh schema data without triggering execution or knowing which module defines the model.

## 3. Scope of implementation

Add a small Python registry module and an offline unittest module. Leave the existing model, exporter, tests, CLI and dependency files unchanged. Produce the two coding-agent records at the specified stages. The only supported tool in this revision is `create_task`.

## 4. What to do

Expose two public names from `moonlight.tool_registry`.

- `ToolSpec` describes one registered tool using the four fields in section 11.
- `TOOL_REGISTRY` maps exact tool names to read-only specifications. The mapping key is the canonical tool name.

Use the mapping’s existing indexing and get operations. A consumer can discover the validator and schema factory by name. Registration must never create a task, run a handler, produce a success response or grant a permission.

## 5. How to do it

1. After Dan approves this contract, read the files in section 7 and inspect the local working tree without changing it. Identify any overlapping work. Create only the understanding report in section 8. **End the turn and wait for Dan’s separate approval.**
2. After approval, recheck the checkout. Preserve unrelated local changes. If another registry or incompatible interface has appeared, explain the conflict before adapting this design.
3. Create the registry module. Use standard-library dataclasses, types, collections.abc and typing, plus Pydantic BaseModel and the two existing symbols from moonlight.schemas.
4. Define ToolSpec as a frozen dataclass with the fields and annotations below. Give it a short docstring explaining that the permission is a requirement and the factory is invoked by consumers.
5. Declare TOOL_REGISTRY with a Mapping annotation. Construct a MappingProxyType directly around a dictionary literal with one entry. Keep no separately accessible reference to its backing dictionary. Store the class and function themselves. Do not instantiate the model or call the factory during registration.
6. Create the tests in section 15. Use the public import path and actual dependencies. Review the complete local diff and untracked files by inspection.
7. Hand Dan the two test commands. Wait for his evidence. Compare results to the reviewed changes, prepare the completion report and stop. Never advance automatically.

## 6. What NOT to do

- Do not add a dispatcher, handler, placeholder callable, task service, fake task ID, agent context or permission evaluator. Task 04 owns dispatch design. Authorization and unknown-tool response policy remain separate checklist work.
- Do not implement dynamic imports, reflection, eval, plugin discovery, registration decorators, runtime mutation APIs or a registry class hierarchy.
- Do not add aliases, normalize case, strip names, infer a default tool or store a second copy of the canonical name inside ToolSpec.
- Do not copy the schema, field constraints or vocabulary into production code. Do not cache a mutable schema dictionary, introduce provider wrappers or add dependencies.
- Do not change previous reports, touch Git state, create branches, stage, commit, push, open PRs or execute tests.

## 7. Existing files and components to inspect

Reviewed [Moonlight main at 09ba0dc](https://github.com/danishshaikh06/Moonlight/tree/09ba0dcd28cec21f2942838d6a809fb23f391c9e). This tree has no existing registry, handler or tools package. Check the local checkout again because it may contain newer changes.

| Inspect | Reason |
|---|---|
| AGENTS.md and applicable nested instructions | Confirm role separation, approval gates, read-only Git and Dan-run tests. |
| docs/implementation/module-01/task-01/ | Review contract and completion evidence. The existing model owns runtime validation. Task 01 reports 12 passing tests. |
| docs/implementation/module-01/task-02/ | Review contract and completion evidence. The exporter returns fresh dictionaries. The combined 22 tests include Task 01. The S10 patch exception belongs to Task 02 only. |
| src/moonlight/schemas.py | Reuse CreateTaskArgs and create_task_args_json_schema exactly. Preserve reject_blank_text. |
| tests/test_create_task_args.py and tests/test_create_task_args_json_schema.py | Follow unittest conventions and preserve the regression suites. |
| src/moonlight/__init__.py | Preserve the CLI and package import behavior. |
| .python-version, pyproject.toml and uv.lock | Python 3.11, uv_build, Pydantic >=2,<3 locked to 2.14.4, pydantic-core 2.50.5. No dependency change required. |

## 8. Files expected to be created or modified

### Directory and file placement

All paths below start at the repository root. Dan creates only the task-03 directory and places the approved planner contract there. The coding agent creates files at their designated stages. Do not create placeholders.

```text
Moonlight/                                      [existing root]
├── AGENTS.md                                   [read only]
├── docs/                                       [existing]
│   └── implementation/                         [existing]
│       └── module-01/                          [existing]
│           ├── task-01/                        [preserve]
│           ├── task-02/                        [preserve]
│           └── task-03/                        [new directory, Dan]
│               ├── task.md                     [planner, Dan places here]
│               ├── task_summary.md             [new, coding agent before coding]
│               └── task_completed_summary.md   [new, coding agent at closeout]
├── src/                                        [existing]
│   └── moonlight/                              [existing]
│       ├── schemas.py                          [reuse unchanged]
│       └── tool_registry.py                    [new after approval]
└── tests/                                      [existing]
    └── test_tool_registry.py                   [new after approval]
```

**Existing files to modify or delete — none.** If a listed new file already exists, inspect it and preserve its history. Never overwrite a prior report.

The short understanding report must cover eleven items in order.

1. Task ID and objective.
2. Observable functionality.
3. Implementation approach.
4. Existing files to modify.
5. New files and exact locations.
6. Applicable engineering practices.
7. Exclusions, including execution and permission enforcement.
8. Tests to write and commands for Dan.
9. Expected results.
10. Ambiguities, missing information or technical concerns.
11. Proposed deviations and reasons.

Use “None” where applicable. End with “Awaiting Dan’s approval to implement this task.” If corrected, revise only this report and stop again.

## 9. Architectural requirements

**Decision for review.** Keep this first registry declarative. The lesson’s illustrative registry carried a handler. At this revision there is no operation behind create_task. A fabricated handler could falsely signal that work was scheduled. The later dispatcher contract must explicitly define how an executable handler is bound before any invocation.

A plain dictionary is simple but allows accidental replacement by a consumer. A read-only proxy and frozen records protect against ordinary assignment with little overhead. They do not isolate hostile Python code or freeze the referenced class and function. The security boundary remains in the future execution service.

Dependency direction is tool_registry importing schemas. The model module must remain independent of the registry. Neither package initialization nor schema generation should depend on runtime services.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Use a single declaration and one focused record. Prefer standard mapping operations. Avoid redundant wrappers, speculative extensibility, configuration and premature optimization.
- **Architecture.** Make dependencies explicit and one-way. Keep declarations, validation, authorization and execution separate. Reuse existing interfaces without new coupling to providers or persistence.
- **Code quality.** Use the exact names and type annotations in section 11. Preserve snake_case fields and uppercase module constants. Keep permission metadata visible in one place. Remove unused imports and obvious comments.
- **Maintainability.** Document the factory and authorization boundary where callers see them. Follow the current package layout. Preserve unrelated formatting and behavior.
- **Security.** Treat requested names and arguments as untrusted. Never resolve arbitrary code or accept caller-defined privileges. Keep secrets out of definitions, logs and tests. Enforce least privilege server-side when authorization is implemented.
- **Testing.** Exercise the actual mapping, records, exporter and validator. Use no mocks for new tests. Test failure paths and integration without weakening existing assertions.
- **Change management.** Inspect the checkout first. Keep changes within section 8. Explain significant decisions, deviations and effects. Obtain approval before changing an agreed interface, architecture or scope.

## 11. Required inputs and outputs

Public imports are ToolSpec and TOOL_REGISTRY from moonlight.tool_registry. The registry type is `Mapping[str, ToolSpec]`. Its only key is the exact string `create_task`. All four ToolSpec fields are required, with no defaults.

| Field | Python annotation | Value for create_task |
|---|---|---|
| description | `str` | `Create a Moonlight task with a title, description, department and priority.` |
| args_model | `type[BaseModel]` | The existing CreateTaskArgs class object |
| schema_factory | `Callable[[], dict[str, Any]]` | The existing create_task_args_json_schema function object |
| required_permission | `str` | `tasks:create` |

Exact lookup returns the registered ToolSpec. Calling its schema_factory with no arguments returns the Task 02 validation schema. Calling its args_model.model_validate with a decoded dictionary retains Task 01 behavior. The registry accepts no task payloads itself.

An indexed missing string key raises KeyError. A get lookup for a missing string returns None. These are ordinary mapping semantics. A future dispatcher will decide how to present errors to a model. Malformed non-string requests are outside this mapping’s typed interface.

## 12. Dependencies and integration requirements

No API routes, database schema changes, migrations, environment variables, network requests or package additions. Use the project’s locked environment. Standard-library references for Python 3.11 are [MappingProxyType](https://docs.python.org/3.11/library/types.html#types.MappingProxyType) and [frozen dataclasses](https://docs.python.org/3.11/library/dataclasses.html#frozen-instances).

The permission identifier follows the Module 01 convention. It is a proposed stable identifier for review. No permission catalog exists in the current checkout. Avoid creating a second definition elsewhere.

## 13. Error handling requirements

Preserve normal mapping exceptions. A caller attempting to assign or delete a registry entry receives TypeError. Ordinary reassignment of a frozen specification field raises FrozenInstanceError. Allow existing validation and schema-generation failures to propagate to their callers unchanged. Never suppress import failures, substitute empty definitions, retry locally or return artificial success.

## 14. Security requirements

Only the explicit key resolves. No fallback to module globals, user-controlled imports or arbitrary function names. A lookup establishes that a definition exists. It makes no decision about the caller’s identity, project, ownership or permissions. A future dispatcher must authorize execution independently and revalidate actual arguments even when an LLM uses the exported JSON Schema. Never expose Python objects or internal permission metadata directly as a provider payload.

## 15. Testing instructions

**Write test code only. Dan runs all tests.** Use standard-library unittest with one discoverable method per ID. Use subtests for variants. Avoid order dependence and state leakage.

| ID and purpose | How to test | Expected result |
|---|---|---|
| R01 Public registry | Import both public names. Inspect the mapping keys and indexed entry. | Exactly create_task at this baseline. Its value is a ToolSpec. |
| R02 Metadata | Compare the entry with the exact string values from section 11. | Description and tasks:create match exactly. |
| R03 Reuse | Compare args_model and schema_factory by object identity with their imports from moonlight.schemas. | Both references are identical to the originals. |
| R04 Export integration | Invoke the registered factory. Compare with a new direct export and inspect properties and additionalProperties. | Equal dictionaries, four expected properties and forbidden extras. |
| R05 Mutation isolation | Save a pristine export. Change the priority enum and title minimum in a second export. Obtain a third via the registry. | The third equals the pristine copy. No injected priority or changed bound persists. |
| R06 Valid arguments | Through args_model.model_validate submit title “Implement JWT”, description “Reject expired tokens on protected routes.”, department engineering and priority normal. | A CreateTaskArgs instance round-trips the payload unchanged. |
| R07 Invalid arguments | Starting with a fresh R06 fixture each time, omit title, set title to five spaces, use priority urgent, or add permissions. | ValidationError identifies the changed field and respectively missing, value_error, literal_error or extra_forbidden. |
| R08 Exact lookup | Try the empty string, a space, CREATE_TASK, create_task with trailing space, unknown and __class__ using both get and indexing. | Each get returns None and indexing raises KeyError. No aliases or fallback. |
| R09 Registry protection | Attempt to replace the existing entry, insert another key and delete create_task. Recheck the original key set and object identity. | Each operation raises TypeError and the original entry remains unchanged. |
| R10 Record protection | Attempt ordinary assignment to required_permission and schema_factory with setattr. Check values afterward. | FrozenInstanceError for both and original values preserved. |
| R11 Silent import | Follow the existing T12 fresh-interpreter pattern with sys.executable and an import of moonlight.tool_registry. Capture output without invoking the CLI. | Exit zero with empty stdout and stderr. Inspect the source separately for absence of eager generation or I/O. |

Dan’s commands from the repository root in WSL

```bash
uv run --locked python -m unittest discover -s tests -p 'test_tool_registry.py' -v
echo $?
uv run --locked python -m unittest discover -s tests -p 'test_*.py' -v
echo $?
```

Expect 11 focused tests and 33 total at the reviewed baseline. The second run includes the first. Both should exit zero with zero failures, errors or required skips. Reconcile discovery changes against the checkout. Record the Python version, exact revision plus working diff or changed-file blob IDs, commands, counts, exit codes and sanitized failures.

R03–R07 cover the existing module boundaries. Generation failure propagation remains covered by Task 02 S10. R05 and R09–R10 cover shared mutation risks. There are no database writes, credentials, network services, authorization decisions or concurrent writers to exercise here. Review for direct keyed lookup and lazy schema generation. No timing threshold or provider benchmark is warranted.

## 16. Expected results and gains

Future consumers can find the real validator, schema factory and declared permission through one exact name. Ordinary consumers cannot accidentally change the registered permission or replace the definition. A caller can modify an exported schema without affecting later calls. No task can be scheduled through this declaration alone.

## 17. Acceptance criteria

1. Section 11 is satisfied by the named public imports and exactly one explicit entry.
2. Registered objects are the original Task 01 and Task 02 objects. Lookup, mutation protection and error behavior match sections 11–14.
3. No existing file is modified or deleted. No execution, authorization, dependencies or provider-specific behavior is added.
4. Dan’s results for the reviewed changes establish successful R01–R11, S01–S10 and T01–T12 coverage. Discovery counts and exit codes are recorded.
5. Both coding-agent reports exist at the proper stages, with approval and verification evidence.

## 18. Completion checklist

- [ ] Dan approved this contract, then separately approved the latest understanding report before coding.
- [ ] The coding agent reviewed the actual checkout and every new file, including untracked files.
- [ ] Dan’s test evidence matches the submitted implementation. Distinguish manual inspection from execution.
- [ ] In task_completed_summary.md document what was implemented, how it works, the purpose of each created, modified or deleted file, and the outcome of each acceptance criterion.
- [ ] Include edge cases, security considerations, regression results, deviations and approvals, known bugs, limitations, technical debt and unverified behavior.
- [ ] Choose one status from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing required evidence precludes completion. Use BLOCKED if a report is needed while awaiting evidence.
- [ ] Stop after the report and wait for Dan. Do not start Task 04 or write the module completion package.

## 19. Known constraints and assumptions

The proposed registry is static and process-local. It does not guarantee provider compatibility or complete runtime validation through JSON Schema alone. In particular, whitespace-only titles can meet exported length bounds and still fail runtime validation. Fresh dictionary generation favors isolation over caching. Revisit that trade-off only with measured evidence and explicit approval.
