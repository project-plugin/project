"""mr_body 검사 테스트. 실행: python -m unittest discover -s harness/tests"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checks"))

from mr_body import check, main  # noqa: E402


class CheckTest(unittest.TestCase):
    def test_passes(self) -> None:
        for body in (
            "영역 산출물: 갱신 필요 — doc#21",
            "- 영역 산출물: 갱신 필요 (group/doc#21)",
            "**영역 산출물:** 갱신 필요 https://gitlab.example/g/doc/-/issues/21",
            "## 확인\n\n- 영역 산출물: 필요 없음 — 테스트만 바꿈\n",
            "영역 산출물: 필요 없음, README 오타",
            "영역 산출물: 필요 없음 — 테스트만\r\n다음 줄",
        ):
            with self.subTest(body=body):
                self.assertIsNone(check(body))

    def test_fails(self) -> None:
        for body, word in (
            ("", "줄이 없습니다"),
            ("산출물 없음", "줄이 없습니다"),
            ("영역 산출물: 갱신 필요", "저장소까지"),
            ("영역 산출물: 갱신 필요 — 나중에", "저장소까지"),
            ("영역 산출물: 갱신 필요 — #21", "저장소까지"),
            ("영역 산출물: 필요 없음", "이유"),
            ("영역 산출물: 필요 없음 — ", "이유"),
            ("영역 산출물: 필요 없음\r\n", "이유"),
            ("영역 산출물: 필요 없음 — <이유>", "자리표시자"),
            ("영역 산출물: 갱신 필요 — <문서 issue>", "자리표시자"),
            ("영역 산출물: 필요 없음 — a\n영역 산출물: 갱신 필요 — doc#1", "둘 이상"),
            ("```\n영역 산출물: 필요 없음 — 예시\n```", "줄이 없습니다"),
            ("<!-- 영역 산출물: 필요 없음 — 예시 -->", "줄이 없습니다"),
            ("> 영역 산출물: 필요 없음 — 인용", "줄이 없습니다"),
            ("~~~\n영역 산출물: 필요 없음 — 예시\n~~~", "줄이 없습니다"),
            ("영역 산출물: 갱신 필요 — 이슈#21", "저장소까지"),
            ("영역 산출물: 갱신 필요 — 참고 -#21", "저장소까지"),
            ("영역 산출물: 갱신 필요 — 참고 .#21", "저장소까지"),
        ):
            with self.subTest(body=body):
                reason = check(body)
                self.assertIsNotNone(reason)
                self.assertIn(word, reason or "")

    def test_own_repo_reference_fails_in_ci(self) -> None:
        os.environ["CI_PROJECT_PATH"] = "g/app"
        try:
            for body in ("영역 산출물: 갱신 필요 — app#12", "영역 산출물: 갱신 필요 — g/app#12",
                         "영역 산출물: 갱신 필요 — https://h/g/app/-/issues/12"):
                with self.subTest(body=body):
                    self.assertIn("이 구현 저장소", check(body) or "")
            self.assertIsNone(check("영역 산출물: 갱신 필요 — g/doc#3"))
        finally:
            del os.environ["CI_PROJECT_PATH"]

    def test_main_reads_env_and_file(self) -> None:
        env = "CI_MERGE_REQUEST_DESCRIPTION"
        os.environ[env] = "영역 산출물: 필요 없음 — 테스트"
        try:
            self.assertEqual(main([]), 0)
            os.environ[env] = "없음"
            self.assertEqual(main([]), 1)
        finally:
            del os.environ[env]
        self.assertEqual(main([]), 2)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mr.md"
            path.write_text("영역 산출물: 갱신 필요 — doc#3", encoding="utf-8")
            self.assertEqual(main(["--file", str(path)]), 0)


if __name__ == "__main__":
    unittest.main()
