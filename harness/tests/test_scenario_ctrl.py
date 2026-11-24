"""scenario_ctrl 검사 테스트 (F-PL-06 9.2). 실행: python -m unittest discover -s harness/tests -v

시나리오 표는 모두 합성 값이다(기능 ID `F-AB-01` 등, 과제 고유 값 없음).
"""

from __future__ import annotations

import contextlib
import io
import re
import sys
import tempfile
import unittest
from pathlib import Path

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))

import scenario_ctrl  # noqa: E402

HEAD = "| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 |\n| --- | --- | --- | --- | --- |\n"
POSITIVE = (2, "[양성] 합성 파일에서 첫 칸 1")
FLAGGED = re.compile(r"^[^ ]*:[0-9]* #")  # 걸린 행 줄 `<파일>:<줄> #<행> <이유>`


def scenario(*rows: tuple[int | str, str], head: str = HEAD) -> str:
    body = "".join(f"| {n} | `F-AB-01-AC1` | bash: `합성 명령` | {expected} | 합성 |\n" for n, expected in rows)
    return f"# 합성 QA 시나리오\n\n## 시나리오\n\n{head}{body}"


def run(*contents: str | bytes | None) -> tuple[int, str]:
    """내용마다 파일을 만들어 한 번에 돌린다. None이면 없는 파일 경로를 넘긴다."""
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for i, content in enumerate(contents):
            path = Path(tmp, f"s{i}.md")
            if isinstance(content, str):
                path.write_text(content, encoding="utf-8")
            elif isinstance(content, bytes):
                path.write_bytes(content)
            paths.append(str(path))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = scenario_ctrl.main(paths)
        return code, out.getvalue()


def flagged(stdout: str) -> list[str]:
    return [line for line in stdout.splitlines() if FLAGGED.match(line)]


class ScenarioCtrlTest(unittest.TestCase):
    def test_f_pl_06_ac16_scenario_ctrl(self) -> None:
        cases = {
            "[없음] + 대조 #2, #2 [양성]": ([(1, "[없음] 걸린 줄 0; 대조: #2"), POSITIVE], 0),
            "#2를 [base]로": ([(1, "[없음] 걸린 줄 0; 대조: #2"), (2, "[base] base에서 첫 칸 1")], 0),
            "대조 여럿 (#2, #3)": ([(1, "[없음] 0; 대조: #2, #3"), POSITIVE, (3, "[base] 1")], 0),
            "대조 없음": ([(1, "[없음] 걸린 줄 0"), POSITIVE], 1),
            "#2가 표지 없음": ([(1, "[없음] 걸린 줄 0; 대조: #2"), (2, "합성 파일에서 첫 칸 1")], 1),
            "#9 (없는 행)": ([(1, "[없음] 걸린 줄 0; 대조: #9"), POSITIVE], 1),
            "대조 여럿 중 하나가 표지 없음": ([(1, "[없음] 0; 대조: #2, #3"), POSITIVE, (3, "첫 칸 1")], 1),
            "표지 없이 로그 0줄": ([(1, "로그 0줄")], 1),
            "표지 없이 첫 칸 0": ([(1, "첫 칸 0")], 1),
            "표지 없이 없음": ([(1, "열린 포트 없음")], 1),
            "표지 없이 없다": ([(1, "요청이 없다")], 1),
            "표지 없이 10줄·AC10·#10": ([(1, "10줄, `F-AB-01-AC10`, #10")], 0),
            "표지 없이 missing=0": ([(1, "`missing=0`")], 1),
            "표지 없이 exit=0": ([(1, "`exit=0`")], 0),
            "[없음 아님] 첫 칸 0": ([(1, "[없음 아님] 첫 칸 0")], 0),
            "exit 0 기대 행": ([(1, "exit 0, 출력 끝 줄이 한계 문장")], 0),
            "30.0": ([(1, "평균 30.0")], 0),
        }
        for name, (rows, want) in cases.items():
            with self.subTest(case=name):
                code, out = run(scenario(*rows))
                self.assertEqual(code, want, out)
                self.assertEqual(len(flagged(out)), 1 if want else 0, out)  # 걸린 행마다 한 줄
                self.assertEqual(out.splitlines()[-1], scenario_ctrl.LIMIT)
        code, out = run(scenario((1, "로그 0줄, 출력 없음"), (2, "[없음] 0")))
        self.assertEqual(code, 1, out)
        self.assertEqual([re.sub(r"^.*?(:\d+ #\d+) .*$", r"\1", x) for x in flagged(out)], [":7 #1", ":8 #2"])
        no_table = "# 합성\n\n- 기대: 첫 칸 0\n\n| # | 절차 |\n| --- | --- |\n| 1 | 합성 |\n"
        errors = {
            "기대 결과 표 없음": no_table,
            "행 번호 겹침": scenario((1, "첫 칸 1"), (1, "첫 칸 1")),
            "행 번호 2a (정수 아님)": scenario((1, "첫 칸 1"), ("2a", "첫 칸 1")),
            "# 열 없음": "| 절차 | 기대 결과 |\n| --- | --- |\n| 합성 | 첫 칸 1 |\n",
            "구분 줄 없음": "| # | 기대 결과 |\n| 1 | 첫 칸 1 |\n",
            "못 읽음": None,
            "UTF-8 아님": b"\xff\xfe\x00\xd8 bad",
        }
        for name, content in errors.items():
            with self.subTest(case=name):
                code, out = run(content)
                self.assertEqual(code, 2, out)
                self.assertEqual(flagged(out), [], out)
        short = scenario((1, "[양성] 첫 칸 1")) + "| 3 | `F-AB-01-AC1` |\n"  # 칸이 모자란 행: 빈 칸으로 읽고 exit 2가 아님
        code, out = run(short)
        self.assertEqual(code, 0, out)
        code, out = run(scenario((1, "로그 0줄")), no_table)  # exit 1 파일 + exit 2 파일
        self.assertEqual(code, 2, out)
        self.assertEqual(len(flagged(out)), 1, out)
        fenced = "```text\n" + scenario((1, "로그 0줄")).split("## 시나리오\n\n", 1)[1] + "```\n"
        self.assertEqual(run(fenced)[0], 2)  # 코드 블록 안 표는 시나리오 표가 아니다


if __name__ == "__main__":
    unittest.main()
