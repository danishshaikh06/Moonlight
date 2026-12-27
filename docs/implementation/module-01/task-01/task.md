# Moonlight · Module 01 · Task 01 of 08
# Validate arguments for create_task

**For Dan’s review. No implementation authorized.** Intended repository location is `docs/implementation/module-01/task-01/task.md`. All paths below are relative to the repository root unless described as siblings.

## 1. Task overview

Module 1 covers LLM basics for agents. This first task defines the four fields a model can propose when requesting task creation. The deliverables after approval are one Python validation model, its dependency declaration and lockfile, and focused test code. No task will actually be created.

**Mandatory first stop** — After Dan approves this contract, read it and inspect section 7. Before changing code, dependencies or tests, create only the sibling `task_summary.md`. In eleven short bullets cover objective, functionality, approach, files to modify, files to create, practices, exclusions, planned tests for Dan, expected results, uncertainties and proposed deviations. Write “none” where appropriate. Stop and wait for Dan’s explicit implementation approval. A request to review or correct the summary does not authorize coding.

## 2. Objective and purpose

A proposed tool call can include invalid departments, missing descriptions or forged ownership fields. Establish one typed input boundary that rejects those mistakes before a future dispatcher calls a handler. Validation establishes shape and allowed values. Authorization stays with the runtime.

## 3. Scope of implementation

Include the argument model and offline tests only. Reuse the existing Python package. The next checklist item owns JSON Schema generation. Registration, dispatch, permissions, unknown-tool handling, plan dependencies and context assembly each remain outside this task.

## 4. What to do

Define a public Pydantic v2 model named `CreateTaskArgs` in `moonlight.schemas`. Make the four fields in section 11 mandatory. Preserve accepted values and reject unexpected keys. Return normal Pydantic validation errors to Python callers. Document the purpose of the class in a short docstring.

## 5. How to do it

After the implementation approval only, follow this order.

1. Recheck the working tree and relevant files against section 7. Preserve Dan’s edits. If a competing schema or package layout has appeared, report the conflict before adapting the plan.
2. From the project root use `uv add --no-sync "pydantic>=2,<3"`. Review the generated dependency diff. Keep Python 3.11 support and the existing build backend. Do not upgrade unrelated packages.
3. Use Pydantic’s BaseModel directly. Configure ConfigDict with strict mode and forbidden extras. Apply Field length bounds to the two text fields and typing.Literal to the closed vocabularies. Use required annotations without defaults.
4. Reject whitespace-only title and description with a field validator that checks whether stripping leaves any characters. Return the original string unchanged. Use ValueError with a fixed message for blank text. Leave type and length checks to Pydantic.
5. Write the test module in section 15. Review the diff manually, hand Dan the execution command and wait for results. Do not execute tests yourself.
6. Review Dan’s evidence against sections 16–18. Write the completion report and stop. Do not start Task 02.

## 6. What NOT to do

- Do not introduce a schema base class, provider wrapper, generic validator framework, custom exception hierarchy or department registry for one model.
- Do not accept aliases, infer priority, silently trim strings, coerce input, ignore extra keys or grant authority based on priority.
- Do not export JSON Schema, create fixtures for future tools, implement a handler or change the CLI.
- Do not scaffold a monorepo, add an API, call an LLM, add persistence or change unrelated dependencies. Avoid duplicate validation passes, network access and payload logging.

## 7. Existing files and components to inspect

Baseline reviewed on 27 December 2026 at [main, 1ba4dcd](https://github.com/danishshaikh06/Moonlight/tree/1ba4dcdeb19a8b00f1cd01dff2409f3670993520).

| Inspect | Preserve or verify |
|---|---|
| `.python-version` and `pyproject.toml` | Python 3.11, minimum 3.11, uv_build, NumPy dependency, moonlight entry point |
| `uv.lock` | Existing resolution across Python versions. Regenerate through uv only |
| `src/moonlight/__init__.py` | Existing main function prints “Hello from moonlight!” |
| `README.md`, `.gitignore`, `LICENSE` | Existing project scope, ignored environments and licensing. Leave intact |

The reviewed tree has no tests, schema module, task reports or repository AGENTS.md. Check for newer instructions and local changes before editing. A documentation-only commit may change the head without affecting these assumptions.

## 8. Files expected to be created or modified

| Path | Action |
|---|---|
| `docs/implementation/module-01/task-01/task_summary.md` | Create before coding and stop |
| `pyproject.toml` | Add Pydantic as a runtime dependency |
| `uv.lock` | Update with uv |
| `src/moonlight/schemas.py` | Create the argument model |
| `tests/test_create_task_args.py` | Create unit and package import tests |
| `docs/implementation/module-01/task-01/task_completed_summary.md` | Create after review of implementation and evidence |

No deletions. Keep the approved contract unchanged. If delivered separately, Dan can place it at the intended location before handoff. Keep all reports beside the contract and preserve earlier task records.

## 9. Architectural requirements

The schema module depends only on Pydantic and the standard library. Future model adapters and dispatchers can import it without starting services. A single module fits the current small package and avoids premature directory changes. Pydantic supplies runtime validation and the later schema export capability. A plain TypedDict would require additional runtime checks. Approval of this task covers only the local Python contract.

## 10. ENGINEERING PRACTICES AND CODING STANDARDS

- **Simplicity.** Keep one readable model and a focused blank-text check. Reuse built-in constraints. Split complex logic only when a responsibility warrants it.
- **Architecture.** Preserve the src layout. Use an explicit, typed interface and one-way imports. Avoid cycles and coupling to providers, storage or orchestration.
- **Code quality.** Use meaningful snake_case fields and test names, PascalCase model names and precise annotations. Keep bounds next to the fields. Remove unused code. Explain non-obvious decisions only.
- **Maintenance.** Follow project conventions. Keep documentation local to the model and report. Avoid speculative options, configuration and premature optimization.
- **Security.** Treat all inputs as untrusted. Grant no permissions. Future authorization belongs on the server. Avoid secrets, raw payload logs and unsafe execution.
- **Testing.** Exercise real validation through the public import. Cover failures and boundaries without mocking the model, weakening assertions or snapshotting unstable error text.
- **Change control.** Inspect first, preserve existing behavior and limit the diff to section 8. Explain deviations and obtain Dan’s approval for scope or architecture changes before making them.

## 11. Required inputs and outputs

The public interface is `from moonlight.schemas import CreateTaskArgs`, followed by `CreateTaskArgs.model_validate(payload)` for a decoded Python dictionary. The return type is CreateTaskArgs. Invalid input raises `pydantic.ValidationError`.

| Required field | Accepted input |
|---|---|
| title | String, 5 through 120 characters inclusive, at least one non-whitespace character |
| description | String, 20 through 4,000 characters inclusive, at least one non-whitespace character |
| department | Exact string from planning, engineering, quality, delivery, intelligence |
| priority | Exact string from low, normal, high, critical |

Lengths use the original string before any blank check. Count Unicode code points. Preserve punctuation, case, surrounding whitespace and embedded newlines in free text. The wire value for Company Intelligence is `intelligence`. No nulls or additional fields.

**Valid fixture**

```json
{
  "title": "Implement JWT",
  "description": "Reject expired tokens on protected routes.",
  "department": "engineering",
  "priority": "normal"
}
```

For this fixture, the model’s `model_dump()` must equal the input dictionary. No generated identifiers, timestamps or status fields.

## 12. Dependencies and integration requirements

Use the existing uv project and Python 3.11. Choose Pydantic v2 and let uv lock a compatible release. Use standard-library unittest and subTest to avoid adding a test dependency for this task. These tests can later run under pytest. No environment variables, credentials, HTTP endpoints, database changes or migrations.

Reference documentation — [Pydantic configuration](https://docs.pydantic.dev/latest/api/config/), [field constraints](https://docs.pydantic.dev/latest/concepts/fields/), [validators](https://docs.pydantic.dev/latest/concepts/validators/) and [uv CLI](https://docs.astral.sh/uv/reference/cli/).

## 13. Error handling requirements

Preserve structured ValidationError details, including field locations and error types. Never catch broad exceptions or silently repair inputs. Raw validation exceptions can include input data. Do not print, log or forward them. A later dispatcher will own safe external error responses. If uv cannot resolve dependencies, report the conflict and leave unrelated constraints intact.

## 14. Security requirements

Reject caller-supplied authority or resource identifiers even when the remaining fields are valid. The model must never interpret text as instructions or evaluate expressions. It neither authenticates callers nor checks whether a principal may create critical work. Do not substitute schema validation for those later controls.

## 15. Testing instructions

**Coding agent writes test code only. Dan executes it.** Use a fresh copy of the valid fixture for each case. On field failures assert ValidationError and inspect structured error locations. Assert the error type where specified. Use subtests for each listed variant.

| ID and behavior | How to test | Expected result |
|---|---|---|
| T01 Public import and round trip | Import from moonlight.schemas, validate fixture and dump | Correct model type and identical dictionary |
| T02 Allowed categories | Exercise all five departments crossed with all four priorities | All 20 pairs accepted unchanged |
| T03 Text boundaries | Use repeated x characters for title lengths 4, 5, 120, 121 and description lengths 19, 20, 4000, 4001 independently | Endpoints pass. Adjacent failures identify the field with string_too_short or string_too_long |
| T04 Missing data | Remove each field separately, then validate an empty dictionary | missing at each absent field, four errors for empty dictionary |
| T05 Null and wrong types | Replace each field separately with null, integer, boolean, list and dictionary. Also try UTF-8 bytes for text | Each rejected at the changed field, no coercion |
| T06 Empty and blank fields | Try empty strings on all fields, then spaces and mixed tabs/newlines of sufficient length on both text fields | Each rejected at the offending field |
| T07 Vocabulary | Try Engineering, engineering with trailing space, finance, HIGH, urgent and normal with leading space in corresponding fields | literal_error for each |
| T08 Forged fields | Add actor_id, permissions, project_id, task_id and an arbitrary extra key separately | extra_forbidden at each added key |
| T09 Invalid top level | Supply null, list and serialized JSON string to model_validate | ValidationError at the root |
| T10 Multiple failures | Omit title, set priority to urgent and add permissions in one call | All three locations reported independently |
| T11 Preserve data | Use a five-code-point Unicode title and multiline description with surrounding spaces and instruction-like text | Exact round trip and original dictionary unchanged |
| T12 Regression | Import moonlight and the schema, capture stdout during import, then invoke existing main separately | Imports silent, original greeting preserved with trailing newline |

Dan’s command from the project root after implementation

```bash
uv run --locked python -m unittest discover -s tests -p 'test_create_task_args.py' -v
```

Record Python version, revision or precise working diff, exit status, collected test count and failure output with sensitive content removed. An unresolved dependency, failed import or zero discovered tests leaves verification incomplete. Database consistency, authenticated access, network failures and concurrent writes have no execution path here. The maximum-length cases cover the defined input limits. No timing threshold is justified for this model.

## 16. Expected results and gains

The future dispatcher can rely on one import for validated arguments. A valid request yields exactly the four proposed fields. A malformed or overprivileged request yields a structured validation error before any work is scheduled. Later schema export can reuse the same constraints. The existing CLI still works.

## 17. Acceptance criteria

1. The project resolves with Python 3.11 and the submitted lockfile. No unrelated dependency or entry-point changes.
2. The public model accepts all section 11 values and preserves them exactly. Every invalid case in section 15 fails as specified.
3. Dan’s execution evidence shows nonzero discovery, coverage of T01–T12, no failures, errors or skipped required cases, and exit code zero.
4. The reviewed diff contains only authorized files and no operational side effects. Both coding-agent records are present at final review.

## 18. Completion checklist

- [ ] Dan approved this contract and then separately approved the short understanding report before coding.
- [ ] File changes match section 8 and all differences have been reviewed.
- [ ] Each test ID maps to test code. Dan’s execution evidence is recorded.
- [ ] Record the implementation, approach, delivered behavior and files created, modified or deleted with their purposes in the sibling completion report.
- [ ] Include criterion-by-criterion evidence, edge cases, security and CLI regression results, deviations with reasons and approval, bugs, limitations, unverified work and technical debt.
- [ ] Use exactly one final status from COMPLETED, COMPLETED WITH KNOWN ISSUES, BLOCKED or FAILED. Missing execution evidence precludes a completion claim. If a report is required while waiting, use BLOCKED and identify missing evidence.
- [ ] Stop after the report. Only Dan can authorize the next task.

## 19. Known constraints and assumptions

The length bounds and closed categories follow Module 1. Rejecting whitespace-only text while preserving valid text is a proposed clarification for Dan’s review. This model cannot establish factual accuracy or detect every unsafe intention. Downstream policy must enforce permissions independently. The planner prepares checklist_completion_summary.md only after every task in this checklist has been completed and reviewed. Beginning Module 2 requires Dan’s approval.
