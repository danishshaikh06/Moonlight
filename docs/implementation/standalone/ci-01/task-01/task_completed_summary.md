# CI-01 verification report

## 1. Implementation summary

CI-01 provides one local and GitHub Actions entry point for locked setup, Ruff lint, Ruff formatting, basedpyright and unittest discovery. The test runner reports discovery and execution counts and rejects empty suites, discovery errors, failures and skips. The diagnostic changes preserve the production interfaces, negative fixtures and assertion strength. The formatting pass was reviewed separately.

## 2. Files changed

| Action | Paths | Purpose |
|---|---|---|
| Created | `.github/workflows/ci.yml` | Defines the repository check for standard pull requests and pushes to `main`. |
| Created | `scripts/check.sh`, `scripts/run_tests.py` | Set up the locked environment, report check outcomes and run the guarded unittest suite. |
| Modified | `.python-version`, `pyproject.toml`, `uv.lock`, `README.md` | Pin the toolchain and dependencies, configure checks and document local usage. |
| Modified | `src/moonlight/agents/agent_permissions.py`, `src/moonlight/protocol/decision_json.py`, `src/moonlight/runtime/execution_context.py`, `src/moonlight/tools/tool_dispatcher.py` | Resolve Ruff import ordering findings. |
| Modified | `tests/agents/test_agent_permissions.py`, `tests/agents/test_agent_registry.py`, `tests/integration/test_tool_turn.py`, `tests/protocol/test_agent_decision.py`, `tests/protocol/test_model_request.py`, `tests/runtime/test_execution_context.py`, `tests/tools/test_create_task_args.py`, `tests/tools/test_create_task_args_json_schema.py`, `tests/tools/test_tool_dispatcher.py`, `tests/tools/test_tool_registry.py` | Resolve reported import and typing findings while retaining the original inputs and assertions. |
| Modified for formatting | `src/moonlight/protocol/agent_decision.py`, `src/moonlight/protocol/model_request.py`, `src/moonlight/runtime/tool_turn.py`, `tests/protocol/test_agent_decision.py`, `tests/runtime/test_execution_context.py`, `tests/tools/test_create_task_args.py`, `tests/tools/test_tool_dispatcher.py` | Apply Ruff formatting only to the seven paths reported by Dan's diagnostic rerun. |
| Modified for the IDE diagnostic | `src/moonlight/protocol/agent_decision.py` | Type the existing annotated union as `TypeForm[AgentDecision]` at the Pydantic adapter boundary. The cast returns the same schema object. |
| Created | `docs/implementation/standalone/ci-01/task-01/task_summary.md`, `docs/implementation/standalone/ci-01/task-01/task_completed_summary.md` | Record the approved understanding and verification evidence. |

Dan placed the standalone checklist and contract. No files were deleted. The module records were outside this assignment.

## 3. Verification

### Executed evidence

- C01. Dan ran `uv run --locked python -m unittest discover -s tests -t . -p 'test_*.py' -v` at `64bb4943decb46a80e8df5237d00189273735fc2`. All 178 tests passed, and the process exited `0`.
- Initial diagnostics. The coding agent ran `./scripts/check.sh` once under Dan's explicit exception. Setup and all 178 tests passed. Ruff reported 13 `I001` findings and eight files to format. basedpyright reported 103 errors and zero warnings. The process exited `1`.
- Before formatting. Dan ran `./scripts/check.sh` and reported clean lint, zero type errors and warnings, and 178 passing tests. Ruff reported seven files to format. Formatting was the sole failed phase, and the process exited `1`.
- After formatting. Dan ran `./scripts/check.sh` and `echo $?`. Setup, lint, formatting, types and tests passed. Ruff reported all 32 files formatted. basedpyright reported zero errors, warnings and notes. The runner discovered and executed 178 tests with zero failures, errors, skips, expected failures, unexpected successes or discovery errors. The process exited `0`. Setup reported uv 0.14.0, CPython 3.11.18, Ruff 0.17.8 and basedpyright 1.40.3.

### Review and revision

The post-format transcript identifies the WSL checkout and command. It contains no SHA. At evidence review, the checkout was at `7728971f24020609b6e96ae246293bed652a48cc` with the following formatting diff and no staged changes. The working-tree fingerprints match the files reviewed immediately after formatting.

| Formatting path | Git blob fingerprint |
|---|---|
| `src/moonlight/protocol/agent_decision.py` | `a9ee7347526cd16482fdbf200ad50c5f9b44f8d7` |
| `src/moonlight/protocol/model_request.py` | `d78874c6d97c1a6768b31fb0dfdd51a1d0e330c6` |
| `src/moonlight/runtime/tool_turn.py` | `cb599cc326651ec3812e4a3a46164f7c535ffe33` |
| `tests/protocol/test_agent_decision.py` | `de4347e9010576d90e86b384e65bf8288aed3570` |
| `tests/runtime/test_execution_context.py` | `a31f8d76645bd6df61792597b7f45930e7763e04` |
| `tests/tools/test_create_task_args.py` | `003459bde095e7a2592067dc856a835b8c1f1962` |
| `tests/tools/test_tool_dispatcher.py` | `4c33d4a7a74b885983d55a7034b97d4f60152910` |

The verbose baseline and post-format runs have the same 178 test IDs in the same order. The counts are 26 agents, 32 protocol, 86 tools, 16 runtime and 18 integration. The reviewed formatting diff only changes wrapping, whitespace and trailing commas. The lock diff adds Ruff, basedpyright and its Node dependency without changing the runtime resolution.

| Criterion | Evidence and outcome |
|---|---|
| A | C01 and the post-format run match on all original tests. C13 is supported by the test ID comparison and diff review. Tooling and diagnostics were reviewed in separate change sets and committed together. Formatting is separately reviewable in the working tree. C02 still needs the clean-environment run. |
| B | The local run reported the pinned versions and passed locked sync. C02 clean-environment coverage, C03 setup rejection probes and C10–C11 hosted setup remain pending. |
| C | The initial run exposed lint and type failures. Dan's pre-format run showed an isolated formatting failure. The post-format run cleared all quality checks. The prescribed C04–C06 and C09 probes remain pending. |
| D | The full suite ran locally and the script returned nonzero on the initial failures. Source inspection confirms the runner checks for empty discovery, skips and failed runs. The C07–C09 probes remain pending. |
| E | Workflow inspection confirms standard pull requests, pushes to `main`, pinned actions, read-only contents permission, disabled credential persistence and uv cache, per-PR cancellation and distinct push groups. C10–C11 have no run URLs or tested SHAs yet. C12 is supported by workflow inspection. |

### Follow-up after the IDE typing change

Dan reran `./scripts/check.sh` and `echo $?` after the `TypeForm` change. Setup, lint, formatting, types and tests all passed. Setup reported the same pinned versions. Ruff reported all 32 files formatted. basedpyright reported zero errors, warnings and notes. All 178 tests passed in 0.455 seconds, with zero failures, errors, skips, expected failures, unexpected successes or discovery errors. The process exited `0`. The 178 verbose test IDs and their order match C01 and the earlier post-format run.

The follow-up transcript contains no SHA. At review, HEAD was still `7728971f24020609b6e96ae246293bed652a48cc`, and the updated working-tree fingerprint for `src/moonlight/protocol/agent_decision.py` was `96e5915713249a494ed2b88878ba2c8f47b010cf`. The type-only change was reviewed against the formatted file. The rerun refreshes the local evidence for A–D. Confirmation from the IDE is still pending.

### Verification at commit `9f28c19`

Dan ran the C02–C09 sequence against `9f28c196e01ca1cafaf399e6d6c92b8b5431d83e` in disposable copies and reported 15 PASS and 0 FAIL. The clean, reused and recovery runs exited `0`. Each intentional failure exited `1`. The local probe results satisfy the outstanding C02–C09 items in criteria A–D.

| Case | Evidence reviewed |
|---|---|
| C02 | Clean and reused environments passed every phase with the pinned versions. Each ran the original 178 tests with zero failures, errors or skips. The sequence verified the baseline test IDs and unchanged file fingerprints. |
| C03 | Wrong uv, missing lock and stale lock each failed setup. The sequence verified the probe files after each run. |
| C04–C06 | The unused import triggered F401, the spacing probe failed formatting with clean lint, and basedpyright blocked both the type error and the warning-only case. The latter reported zero errors and one warning. |
| C07–C08 | Zero discovery failed explicitly. The separate assertion, import and skip probes reported the expected failure, discovery error and skip respectively. |
| C09 | The lint probe exited `1` with all 178 tests passing. The fresh recovery copy passed every phase. |

The [main push workflow run](https://github.com/danishshaikh06/Moonlight/actions/runs/52539940419) satisfies C11. The job log records checkout SHA `9f28c196e01ca1cafaf399e6d6c92b8b5431d83e`, read-only contents permission, the pinned tool versions and the direct `./scripts/check.sh` invocation. It reports 178 passing tests with zero failures, errors or skips, and all four check phases passed. Git records `scripts/check.sh` as `100755` at that revision. This resolves the earlier executable-mode blocker and supplies hosted evidence for criteria B and E. C10 remains pending.

## 4. Deviations

Dan authorized a one-time exception for the coding agent to execute the initial diagnostic command. Dan supplied the later diagnostic and post-format results and explicitly approved the formatting pass. The initial commit recorded the script as `100644`. Dan corrected it to `100755` in `9f28c19`.


## 6. Final status

**Completed**
