import json
import subprocess
import sys
import unittest
from pathlib import Path


class Module02CheckpointTests(unittest.TestCase):
    def test_l10_11_checkpoint_reports_exact_records_and_observed_counts(self) -> None:
        root = Path(__file__).resolve().parents[2]
        process = subprocess.run(
            [sys.executable, "examples/module_02_agent.py", "checkpoint"],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertEqual(process.stderr, "")
        self.assertEqual(
            json.loads(process.stdout),
            {
                "completed_step_ids": ["requirements", "verification"],
                "records": [
                    {
                        "title": "Define authentication requirements",
                        "description": "Document sign-in, sign-out, and account recovery requirements.",
                        "department": "planning",
                        "priority": "high",
                    },
                    {
                        "title": "Plan authentication verification",
                        "description": "Plan checks for the documented authentication requirements.",
                        "department": "quality",
                        "priority": "normal",
                    },
                ],
                "model_calls": 4,
                "handler_calls": 2,
                "admitted_steps": 6,
            },
        )
