import importlib.util
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import avengers
import hc_rex


class RoutingTests(unittest.TestCase):
    def cli(self, *args, env=None, text=None):
        return subprocess.run([sys.executable, str(ROOT / "scripts/avengers.py"), *args],
                              capture_output=True, text=True, input=text, env=env)

    def test_carbon_and_neon_are_explicit(self):
        for role, model in [("architecture", "gemini-4-carbon-high"),
                            ("implementation", "gemini-4-neon-high")]:
            result = self.cli(role, "Do the task.", "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["transport"], "direct")
            self.assertEqual(data["argv"][2], model)

    def test_claude_override_cannot_use_agy(self):
        result = self.cli("review", "Review.", "--model", "opus", "--dry-run")
        data = json.loads(result.stdout)
        self.assertEqual(data["provider"], "claude")
        self.assertEqual(data["transport"], "hc-rex")
        self.assertNotIn("--dangerously-skip-permissions", data["argv"])
        denied = self.cli("review", "Review.", "--model", "opus", "--provider", "agy", "--dry-run")
        self.assertNotEqual(denied.returncode, 0)

    def test_fable_and_sol_have_external_routes(self):
        for role, binary, model in [("design-review", "claude", "fable"),
                                    ("edge-cases", "codex", "gpt-6.2-sol")]:
            data = json.loads(self.cli(role, "Review.", "--dry-run").stdout)
            self.assertEqual(data["transport"], "hc-rex")
            self.assertEqual(data["argv"][0], binary)
            self.assertEqual(data["model"], model)

    def test_unknown_agy_model_never_starts_inference(self):
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory) / "agy"
            fake.write_text("#!/usr/bin/env python3\nimport sys\n"
                            "if sys.argv[1:] == ['models']:\n"
                            " print('gemini-4-carbon-high\\tCarbon')\n"
                            "else: raise SystemExit(99)\n")
            fake.chmod(0o755)
            env = dict(os.environ, AVENGERS_AGY_BIN=str(fake))
            result = self.cli("architecture", "Task.", "--model", "missing", env=env)
            self.assertEqual(result.returncode, 2)
            self.assertIn("absent", result.stderr)

    def test_task_is_one_argument_and_exit_code_propagates(self):
        with tempfile.TemporaryDirectory() as directory:
            fake = Path(directory) / "agy"
            log = Path(directory) / "args.json"
            fake.write_text("#!/usr/bin/env python3\nimport sys,json,os\n"
                            "if sys.argv[1:] == ['models']:\n"
                            " print('gemini-4-carbon-high\\tCarbon')\n"
                            "else:\n"
                            " open(os.environ['TRACE'], 'w').write(json.dumps(sys.argv[1:]))\n"
                            " raise SystemExit(7)\n")
            fake.chmod(0o755)
            task = "Quotes '\"; $(touch forbidden);\nsecond line"
            result = self.cli("architecture", task,
                              env=dict(os.environ, AVENGERS_AGY_BIN=str(fake), TRACE=str(log)))
            self.assertEqual(result.returncode, 7)
            args = json.loads(log.read_text())
            self.assertEqual(len(args), 6)
            self.assertTrue(args[-1].endswith(task))

    def test_hc_command_is_quoted_and_detached(self):
        calls = []
        def run(argv, **kwargs):
            calls.append(argv)
            return subprocess.CompletedProcess(argv, 0, stdout="NAME\navengers\n")
        command = ["claude", "--model", "fable", "--", "A '; $(echo bad)\nB"]
        with patch("hc_rex.shutil.which", side_effect=lambda name: "/bin/" + name), \
             patch("hc_rex.subprocess.run", side_effect=run):
            hc_rex.launch("avengers-test", ROOT, command)
        start = next(x for x in calls if x[:2] == ["hc", "run"])
        self.assertIn("--outlive-parent", start)
        self.assertIn("--no-parent", start)
        self.assertEqual(shlex.split(start[-1]), command)
        self.assertEqual(calls[-1][-3:], ["hc", "attach", "avengers-test"])

    def test_rex_failure_reports_live_hc_worker(self):
        def run(argv, **kwargs):
            if argv[:2] == ["rex", "new"]:
                raise subprocess.CalledProcessError(1, argv)
            return subprocess.CompletedProcess(argv, 0, stdout="")
        with patch("hc_rex.shutil.which", side_effect=lambda name: "/bin/" + name), \
             patch("hc_rex.subprocess.run", side_effect=run):
            with self.assertRaisesRegex(RuntimeError, "hc attach avengers-test"):
                hc_rex.launch("avengers-test", ROOT, ["python3", "-V"])

    def test_empty_stdin_is_rejected(self):
        result = self.cli("architecture", text="")
        self.assertEqual(result.returncode, 2)
        self.assertIn("empty", result.stderr)


if __name__ == "__main__":
    unittest.main()
