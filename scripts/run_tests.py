import sys
import unittest
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    loader = unittest.TestLoader()
    try:
        suite = loader.discover(
            start_dir=str(root / "tests"), pattern="test_*.py", top_level_dir=str(root)
        )
    except ImportError as error:
        print(f"Test discovery failed: {error}", file=sys.stderr)
        return 1

    discovered = suite.countTestCases()
    print(f"Discovered {discovered} tests", flush=True)
    if discovered == 0:
        print("No tests discovered", file=sys.stderr)
        return 1

    result = unittest.TextTestRunner(verbosity=2).run(suite)
    print(
        f"Tests: discovered={discovered}, run={result.testsRun}, "
        f"failed={len(result.failures)}, errored={len(result.errors)}, "
        f"skipped={len(result.skipped)}, expected failures={len(result.expectedFailures)}, "
        f"unexpected successes={len(result.unexpectedSuccesses)}, "
        f"discovery errors={len(loader.errors)}",
        flush=True,
    )
    if result.testsRun == 0 or result.testsRun != discovered:
        print("Executed test count does not match nonempty discovery", file=sys.stderr)
        return 1
    if loader.errors or result.skipped or result.expectedFailures or not result.wasSuccessful():
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
