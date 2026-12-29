Intial Phase of moonlight

## Local checks

Use Bash in WSL with uv **0.14.0** on `PATH` and access to the locked package sources. From the repository root, run the same command as the GitHub Actions workflow.

```bash
./scripts/check.sh
```

The script uses the exact managed Python in `.python-version`, installs it if needed and synchronizes the repository `.venv` against `uv.lock`. Setup errors stop the run. After setup the script runs Ruff lint, Ruff formatting checks, basedpyright and the full unittest suite. It reports each phase and exits nonzero if any required phase fails. Type warnings, empty discovery and skips fail the checks. Verification leaves source files and the lockfile intact.

Keep formatting in a separate change. After reviewing diagnostics and obtaining formatting approval, run `uv run --no-sync ruff format` with explicit paths to the affected Python files. Review the formatting diff, then rerun `./scripts/check.sh` for fresh results.
