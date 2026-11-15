"""mr_body 검사 테스트. 실행: python -m unittest discover -s harness/tests"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))

from mr_body import check, main  # noqa: E402


class CheckTest(unittest.TestCase):
    def test_passes(self) -> None:
        for body in (
            "영역 산출물: 갱신 필요 — doc#21",
            "- 영역 산출물: 갱신 필요 (#21)",
            "**영역 산출물:** 갱신 필요 https://gitlab.example/g/doc/-/issues/21",
            "## 확인\n\n- 영역 산출물: 필요 없음 — 테스트만 바꿈\n",
            "영역 산출물: 필요 없음, README 오타",
        ):
            with self.subTest(body=body):
                self.assertIsNone(check(body))

    def test_fails(self) -> None:
        for body, word in (
            ("", "줄이 없습니다"),
            ("산출물 없음", "줄이 없습니다"),
            ("영역 산출물: 갱신 필요", "issue 링크"),
            ("영역 산출물: 갱신 필요 — 나중에", "issue 링크"),
            ("영역 산출물: 필요 없음", "이유"),
            ("영역 산출물: 필요 없음 — ", "이유"),
            ("영역 산출물: 필요 없음 — a\n영역 산출물: 갱신 필요 — #1", "둘 이상"),
        ):
            with self.subTest(body=body):
                reason = check(body)
                self.assertIsNotNone(reason)
                self.assertIn(word, reason or "")

    def test_main_reads_env_and_file(self) -> None:
        import os
        import tempfile

        os.environ["CI_MERGE_REQUEST_DESCRIPTION"] = "영역 산출물: 필요 없음 — 테스트"
        try:
            self.assertEqual(main([]), 0)
            os.environ["CI_MERGE_REQUEST_DESCRIPTION"] = "없음"
            self.assertEqual(main([]), 1)
        finally:
            del os.environ["CI_MERGE_REQUEST_DESCRIPTION"]
        self.assertEqual(main([]), 2)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mr.md"
            path.write_text("영역 산출물: 갱신 필요 — doc#3", encoding="utf-8")
            self.assertEqual(main(["--file", str(path)]), 0)


if __name__ == "__main__":
    unittest.main()
