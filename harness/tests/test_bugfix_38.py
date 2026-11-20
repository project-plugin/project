"""project#38 bugfix 테스트. 입력은 모두 합성 값이다. 실행: python -m unittest discover -s harness/tests -v"""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

from test_ac_ids import issue, run

HARNESS = Path(__file__).resolve().parents[1]


class BugfixTest(unittest.TestCase):
    def test_bugfix_ac_ids_format_message(self) -> None:
        code, out, _ = run(issue(("`BAD-1`", "테스트", "test_bad_1")), "")
        self.assertEqual(code, 2)
        self.assertIn("F-<영역>-<번호>-AC", out)

    def test_bugfix_install_help(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(HARNESS / "install.py"), "--help"], capture_output=True, text=True, encoding="utf-8"
        )
        self.assertEqual(proc.returncode, 0)
        self.assertIn("usage", proc.stdout)


if __name__ == "__main__":
    unittest.main()
