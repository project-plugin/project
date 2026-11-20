"""stage_read 검사 테스트 (F-PL-11 3.5, AC12). 실행: python -m unittest discover -s harness/tests -v

임시 폴더에 합성 project 폴더(README·단계 파일·STRUCTURE.md·harness/stage_read.toml)를 만들어 돌린다. 글은 모두 합성 값이다.
"""

from __future__ import annotations

import contextlib
import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))

import bundle  # noqa: E402
import stage_read  # noqa: E402

MASTER_LIMIT = 3000
ALWAYS_LIMIT = 2000


def skill(name: str) -> str:
    return f"---\nname: {name}\ndescription: 합성 입구 {name}\n---\n\n# {name}\n\n합성 입구 본문 {name}\n"


README = f"""# 합성 마일스톤

## 단계 파일

| 단계 | 파일 | 입구 |
| --- | --- | --- |
| 0 앞 | [skills/brief/template.md](../skills/brief/template.md) | `brief` |
| 1 | [stages/1-design.md](stages/1-design.md) | `design` |
| 7 산출물 | [deliverables.md](deliverables.md) | `run` |
| 8·9 | [stages/8-9-close.md](stages/8-9-close.md) | `close` |

**분량 예산** (`wc -m`): 마스터 컨텍스트 {MASTER_LIMIT:,}자, 늘 읽힘(`AGENTS.md` + 모든 `SKILL.md` `description`) {ALWAYS_LIMIT:,}자.
"""

STRUCTURE = """# 합성 구조

## 개념 (L1)

| ID | 개념 | 붙는 불변 조건 | 원본 |
| --- | --- | --- | --- |
| K1 | 결정 | I4 | `milestone/README.md` |
| K2 | 설계 | I1 | `milestone/stages/1-design.md` |
| K3 | 상태 | I7 | `milestone/README.md` |
| K4 | 판정 | I2 | `council/evidence.md` |
| K6 | 품질 | I2 | `rules/quality-axes.md` |
| K7 | 변경 | I1 | `STRUCTURE.md` |
"""

DESIGN = """함께 읽음(작성): [STRUCTURE.md](../../STRUCTURE.md), [quality-axes.md](../../rules/quality-axes.md)
함께 읽음(리뷰): [evidence.md](../../council/evidence.md)
함께 읽음(끝): [STRUCTURE.md](../../STRUCTURE.md)

# 합성 1단계

합성 설계 단계 본문.
"""

CLOSE = """함께 읽음(8): [deliverables.md](../deliverables.md), [evidence.md](../../council/evidence.md)
함께 읽음(9): [STRUCTURE.md](../../STRUCTURE.md), [backlog.md](../backlog.md)

# 합성 8~9단계

합성 merge·회고 본문.
"""

TOML = """[contexts]
"0 앞" = ["K1"]
"1 작성" = ["K1", "K2", "K6", "K7"]
"1 리뷰" = ["K1", "K2", "K4"]
"1 끝" = ["K1", "K2", "K7"]
"7 산출물" = ["K3", "K4"]
"8" = ["K1", "K3", "K4"]
"9" = ["K1", "K3", "K7"]
designer = ["K6"]

[roles]
designer = "council/roles/designer.md"

[files]
"STRUCTURE.md" = ["K7"]
"milestone/README.md" = ["K1", "K3"]
"milestone/stages/1-design.md" = ["K1", "K2"]
"milestone/stages/8-9-close.md" = ["K1", "K3", "K7"]
"milestone/deliverables.md" = ["K3", "K4"]
"milestone/backlog.md" = ["K7"]
"council/evidence.md" = ["K4"]
"council/roles/designer.md" = ["K6"]
"rules/quality-axes.md" = ["K6"]
"rules/ux-principles.md" = ["K6"]
"rules/big.md" = ["K4"]
"skills/brief/SKILL.md" = ["K1"]
"skills/brief/template.md" = ["K1"]
"skills/design/SKILL.md" = ["K1", "K2"]
"skills/run/SKILL.md" = ["K3", "K4"]
"skills/close/SKILL.md" = ["K1", "K7"]
"""

FILES = {
    "AGENTS.md": "# 합성 헌법\n",
    "STRUCTURE.md": STRUCTURE,
    "milestone/README.md": README,
    "milestone/stages/1-design.md": DESIGN,
    "milestone/stages/8-9-close.md": CLOSE,
    "milestone/deliverables.md": "함께 읽음: [evidence.md](../council/evidence.md)\n\n# 합성 산출물\n\n합성 산출물 본문.\n",
    "milestone/backlog.md": "# 합성 대기\n",
    "council/evidence.md": "# 합성 근거\n\n합성 근거 본문.\n",
    "council/roles/designer.md": "함께 읽음: [ux-principles.md](../../rules/ux-principles.md), "
                                 "[quality-axes.md](../../rules/quality-axes.md)\n\n# 합성 디자이너\n",
    "rules/quality-axes.md": "# 합성 품질 축\n",
    "rules/ux-principles.md": "# 합성 UX\n",
    "skills/brief/template.md": "# 합성 요청서 틀\n",
    "skills/brief/SKILL.md": skill("brief"),
    "skills/design/SKILL.md": skill("design"),
    "skills/run/SKILL.md": skill("run"),
    "skills/close/SKILL.md": skill("close"),
    "harness/stage_read.toml": TOML,
}

DUP = "합성 중복 줄: 같은 기준 문장을 두 파일에 그대로 적으면 중복으로 잡힌다(마흔 자 넘김)."


class StageReadTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name, "project")
        for rel, text in FILES.items():
            self.write(rel, text)

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def append(self, rel: str, text: str) -> None:
        self.write(rel, (self.root / rel).read_text(encoding="utf-8") + text)

    def replace(self, rel: str, old: str, new: str) -> None:
        text = (self.root / rel).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.write(rel, text.replace(old, new))

    def run_check(self, *extra: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = stage_read.main(["--root", str(self.root), *extra])
        return code, out.getvalue()

    def test_f_pl_11_ac12_normal_passes(self) -> None:
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        for name in ("마스터 0 앞", "마스터 1 작성", "마스터 1 리뷰", "마스터 1 끝", "마스터 7 산출물", "마스터 8", "마스터 9",
                     "역할 designer"):
            self.assertIn(f"[stage-read] {name}: ", out)
        two = sum(len(FILES[r]) for r in ("milestone/README.md", "milestone/deliverables.md", "council/evidence.md",
                                          "skills/run/SKILL.md"))
        self.assertIn(f"[stage-read] 마스터 7 산출물: {two}자 / 상한 {MASTER_LIMIT}", out)  # 합 = 목록 파일 글자 수
        self.assertIn("결과: 통과", out)

    def test_f_pl_11_ac12_source_not_listed_is_missing(self) -> None:
        self.replace("milestone/stages/1-design.md", "함께 읽음(끝): [STRUCTURE.md](../../STRUCTURE.md)", "함께 읽음(끝): 없음")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn("빠진 것: 마스터 1 끝 K7 원본 STRUCTURE.md", out)

    def test_f_pl_11_ac12_source_only_conditional_is_missing(self) -> None:
        self.replace("milestone/stages/1-design.md", "함께 읽음(끝): [STRUCTURE.md](../../STRUCTURE.md)",
                     "함께 읽음(끝): 조건부: [STRUCTURE.md](../../STRUCTURE.md)")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn("빠진 것: 마스터 1 끝 K7 원본 STRUCTURE.md (조건부에만 있음)", out)

    def test_f_pl_11_ac12_file_without_context_concept_is_unused(self) -> None:
        self.replace("milestone/deliverables.md", "함께 읽음: [evidence.md](../council/evidence.md)",
                     "함께 읽음: [evidence.md](../council/evidence.md), [backlog.md](backlog.md)")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn("안 쓰는 것: 마스터 7 산출물 milestone/backlog.md (붙는 개념 K7)", out)

    def test_f_pl_11_ac12_same_40_char_line_is_duplicate(self) -> None:
        self.append("milestone/deliverables.md", f"\n{DUP}\n")
        self.append("council/evidence.md", f"\n  {DUP}\n")  # 공백을 정리해 같은 줄
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn("중복: 마스터 7 산출물 milestone/deliverables.md · council/evidence.md", out)
        short = "짧은 같은 줄(마흔 자 아래)."
        self.replace("milestone/deliverables.md", DUP, short)
        self.replace("council/evidence.md", DUP, short)
        self.assertEqual(self.run_check()[0], 0)  # 대조: 40자 아래는 세지 않는다

    def test_f_pl_11_ac12_master_over_limit_needs_exception(self) -> None:
        self.append("milestone/deliverables.md", "가" * MASTER_LIMIT)
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"예외 필요: 마스터 7 산출물 \d+")
        self.assertRegex(out, r"예외 필요: 마스터 8 \d+")

    def test_f_pl_11_ac12_master_over_limit_with_approval_passes(self) -> None:
        self.append("milestone/deliverables.md", "가" * MASTER_LIMIT)
        code, out = self.run_check("--limit-approved", "합성 승인 문구")
        self.assertEqual(code, 0, out)
        self.assertIn('분량 예산 예외 승인: "합성 승인 문구"', out)
        self.replace("milestone/stages/1-design.md", "함께 읽음(끝): [STRUCTURE.md](../../STRUCTURE.md)", "함께 읽음(끝): 없음")
        self.assertEqual(self.run_check("--limit-approved", "합성 승인 문구")[0], 1)  # 승인은 상한만 덮는다

    def test_f_pl_11_ac12_conditional_pushes_over_limit(self) -> None:
        self.write("rules/big.md", "나" * (MASTER_LIMIT - 500))
        self.replace("milestone/deliverables.md", "함께 읽음: [evidence.md](../council/evidence.md)",
                     "함께 읽음: [evidence.md](../council/evidence.md) 조건부: [big.md](../rules/big.md)")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"예외 필요: 마스터 7 산출물 \d+")
        self.assertIn("(조건부: rules/big.md)", out)
        self.write("rules/big.md", "나" * 10)
        self.assertEqual(self.run_check()[0], 0)  # 대조: 조건부를 작게 하면 통과

    def test_f_pl_11_ac12_role_over_limit(self) -> None:
        self.write("rules/ux-principles.md", "다" * (bundle.RULE_LIMIT + 1))
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"예외 필요: 역할 designer \d+")
        self.assertNotIn("예외 필요: 마스터", out)

    def test_f_pl_11_ac12_rules_file_without_concept(self) -> None:
        self.write("rules/orphan.md", "# 합성 고아 기준서\n")
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        self.assertIn("개념 없음: rules/orphan.md", out)

    def test_f_pl_11_ac12_missing_toml_is_input_error(self) -> None:
        (self.root / "harness" / "stage_read.toml").unlink()
        code, out = self.run_check()
        self.assertEqual(code, 2, out)
        self.assertIn("입력 오류", out)
        shutil.rmtree(self.root / "harness")
        self.assertEqual(self.run_check()[0], 2)


    def test_stage_read_multiline_description_is_input_error(self) -> None:
        for value in (">\n  여러 줄 설명", "|\n  여러 줄 설명", "첫 줄\n  이어지는 줄", ""):
            with self.subTest(value=value):
                self.write("skills/run/SKILL.md", f"---\nname: run\ndescription: {value}\n---\n\n# run\n")
                code, out = self.run_check()
                self.assertEqual(code, 2, out)
                self.assertIn("skills/run/SKILL.md: description이 한 줄 값이 아닙니다", out)
        self.write("skills/run/SKILL.md", skill("run"))
        self.assertEqual(self.run_check()[0], 0)  # 대조: 한 줄 값이면 통과


if __name__ == "__main__":
    unittest.main()
