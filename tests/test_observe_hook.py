import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "codex" / "observe-hook.py"


class ObserveHookInputTests(unittest.TestCase):
    def run_hook(self, stdin):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, CODEX_HOME=home)
            result = subprocess.run(
                [sys.executable, str(HOOK)],
                input=stdin,
                capture_output=True,
                text=True,
                env=env,
                timeout=30,
            )
            log = Path(home, "observe-hook.log").read_text(encoding="utf-8")
        return result, log

    def test_malformed_payload_exits_quietly_and_is_logged(self):
        for stdin in ("", "not json", "[1, 2]"):
            with self.subTest(stdin=stdin):
                result, log = self.run_hook(stdin)
                self.assertEqual(0, result.returncode)
                self.assertNotIn("Traceback", result.stderr)
                self.assertIn("unreadable hook payload", log)


if __name__ == "__main__":
    unittest.main()
