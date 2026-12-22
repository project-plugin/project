"""draft_gate 검사 테스트 (F-PL-03 3.3). 실행: python -m unittest discover -s harness/tests -v

원장·MR·issue·SHA는 모두 합성 값이다. 받기 모드는 GitLab에 닿지 않는 가짜 glab(합성 응답)으로 돌린다.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

CHECKS = Path(__file__).resolve().parents[1] / "checks"
sys.path.insert(0, str(CHECKS))

import draft_gate  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fake_cli import make_cli  # noqa: E402

GROUP, REPO, DOC = "grp", "repo-a", "grp/doc"
PROJECT = f"{GROUP}/{REPO}"
HEAD, OTHER, THIRD, OLD = "a" * 40, "b" * 40, "c" * 40, "d" * 40
MILESTONE = "ms-synth"
WORK_COLUMNS = draft_gate.build_schema(draft_gate.read_schemas(draft_gate.TEMPLATE), 2).work_columns
JUDGE_HEAD = ["AC ID", "증거 종류", "재현 명령 또는 시나리오", "측정값·결과 (증거 링크)", "판정한 head SHA", "판정"]


def md_table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows])


def work(issue: str = f"{REPO}#5", mr: str = "!6", kind: str = "feature", feature: str = "F-AB-01",
         depends: str = "없음") -> list[str]:
    return [kind, feature, issue, depends, "-", "-", mr, "7", "1 / 0 / 0", "QA", "-", ""]


CMD = "`python -m unittest`"
RESULT = "[합성 결과](https://gitlab.example/grp/doc/-/issues/40#note_1)"


def row(ac: str, head: str = HEAD, value: str = "통과", result: str = RESULT, cmd: str = CMD) -> list[str]:
    return [f"`{ac}`", "테스트", cmd, result, head, value]


def mrrow(mr: str = "!6", head: str = HEAD, rel: str = "같음", repo: str = REPO) -> list[str]:
    return [repo, mr, head, rel]


def ledger(works=None, rows=None, mrs=None, waivers: str = "면제: 없음", subs: tuple[str, ...] = (),
           first: str = "원장 형식: 2", judge_head=None, work_head=None) -> str:
    works = [work()] if works is None else works
    rows = [row("F-AB-01-AC1")] if rows is None else rows
    mrs = [mrrow()] if mrs is None else mrs
    parts = [
        first, "갱신: 2026-01-01T00:00:00Z", "", "## 계획", "", "- 목표: 합성", "",
        "## 일감", "", md_table(work_head or WORK_COLUMNS, works), "", "- merge 순서: 문서 → repo-a", "",
        "## AC 판정 표 (정본)", "", md_table(judge_head or JUDGE_HEAD, rows), "",
        "### MR별 판정 head", "", md_table(["저장소", "MR", "판정한 head (40자)", "관계"], mrs), *subs, "",
        "### 면제", "", waivers, "",
        "### Draft 게이트", "", "- [ ] !6 `draft_gate.py` exit 0", "",
        "### merge 뒤 검증", "", "### 반려 이력", "",
    ]
    return "\n".join(parts) + "\n"


def waiver_table(*rows: list[str]) -> str:
    return md_table(["AC ID", "면제한 head (40자)", "날짜", "사용자 문구"], list(rows))


def issue_body(*acs: str, kind: str = "테스트", extra: str = "", head: str | None = None) -> str:
    rows = [[f"`{a}`", kind, "test_*"] for a in acs] or [["-", "QA 시나리오", "README 확인"]]
    note = "" if acs else "\nAC ID 검사: 해당 없음 — 합성 bugfix\n"
    table = md_table(["AC ID", "이 저장소의 증거", "확인 방법"], rows) if head is None else head
    return f"## 할 일\n\n합성\n\n## 완료 조건\n\n{table}\n{note}\n## 실행\n\n{extra}\n"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def mr(iid: int = 6, head: str = HEAD, closes: str = "Closes #5", **extra) -> dict:
    data = {"project": PROJECT, "iid": iid, "sha": head, "target_branch": "dev", "state": "opened", "draft": True,
            "milestone": {"title": MILESTONE}, "description": f"합성 MR\n\n{closes}\n",
            "head_pipeline": {"sha": head, "status": "success"}, "merged_at": None}
    return data | extra


def issue_entry(iid: int, body: str, labels=("feature",)) -> dict:
    return {"iid": iid, "labels": list(labels), "description": body, "sha256": sha(body)}


def ledger_entry(iid: int, body: str) -> dict:
    return {"project": DOC, "iid": iid, "title": f"[{MILESTONE}] 합성", "state": "opened",
            "labels": ["ledger", "docs"], "description": body, "sha256": sha(body)}


def snapshot(ledgers=None, issues=None, the_mr=None, related=None, ancestry=None) -> dict:
    ledgers = [ledger()] if ledgers is None else ledgers
    issues = {5: issue_body("F-AB-01-AC1")} if issues is None else issues
    return {
        "version": 1, "fetched_at": "2026-01-01T00:00:00Z", "host": "gitlab.example", "harness": "0" * 40,
        "glab": {"path": "/synthetic/glab", "version": "glab 0.0.0 (synthetic)"},
        "ledgers_source": {"project": DOC, "from": "설정 [git] ledger_repo"},
        "mr": the_mr or mr(), "default_branch": "dev",
        "ledgers": [ledger_entry(40 + i, body) for i, body in enumerate(ledgers)],
        "related_mrs": related or {},
        "issues": {str(k): v if isinstance(v, dict) else issue_entry(k, v) for k, v in issues.items()},
        "ancestry": ancestry or [], "calls": ["glab --version"],
    }


def gate(snap: dict) -> tuple[int, str]:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp, "gate.json")
        path.write_text(json.dumps(snap, ensure_ascii=False), encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = draft_gate.main(["--from-snapshot", str(path)])
        return code, out.getvalue()


def without_sha(stdout: str) -> str:
    return "\n".join(line for line in stdout.splitlines() if "sha256" not in line)


# ---------------------------------------------------------------- 가짜 glab (합성 응답, GitLab에 닿지 않음)

FAKE_GLAB = r'''
import json, os, sys
args = sys.argv[1:]
with open(os.environ["FAKE_GLAB_LOG"], "a", encoding="utf-8") as f:
    f.write(json.dumps(args) + "\n")
if args == ["--version"]:
    print("glab 0.0.0-fake (synthetic)")
    print("두 번째 줄")
    sys.exit(0)
with open(os.environ["FAKE_GLAB_RESPONSES"], encoding="utf-8") as f:
    reply = json.load(f).get(args[-1])
if reply is None:
    sys.exit(1)
if isinstance(reply, dict) and "__exit__" in reply:
    sys.exit(reply["__exit__"])
if isinstance(reply, dict) and "__raw__" in reply:
    sys.stdout.write(reply["__raw__"])
    sys.exit(0)
sys.stdout.write(json.dumps(reply, ensure_ascii=False))
'''


def enc(path: str) -> str:
    return path.replace("/", "%2F")


def ledgers_path(project: str = DOC) -> str:
    return f"projects/{enc(project)}/issues?labels=ledger&milestone={MILESTONE}&state=all&per_page=100"


def doc_mrs_path(project: str = DOC) -> str:
    return f"projects/{enc(project)}/merge_requests?milestone={MILESTONE}&state=all&per_page=100"


def doc_mr(iid: int, created_at: str, labels=("docs",), state="opened", draft=False) -> dict:
    return {"iid": iid, "state": state, "draft": draft, "labels": list(labels),
            "milestone": {"title": MILESTONE}, "created_at": created_at}


DOC_MRS = [doc_mr(11, "2026-01-01T00:00:01Z"), doc_mr(12, "2026-01-01T00:00:02Z", ("docs", "deliverables"), draft=True)]


def raw_mr(iid: int = 6, head: str = HEAD, closes: str = "Closes #5") -> dict:
    data = mr(iid, head, closes)
    data.pop("project")
    return data


def responses(ledgers: list[str] | None = None, issues: dict | None = None, mrs: dict | None = None) -> dict:
    issues = {5: issue_body("F-AB-01-AC1")} if issues is None else issues
    mrs = {6: raw_mr()} if mrs is None else mrs
    data = {f"projects/{enc(PROJECT)}": {"default_branch": "dev", "path": REPO}}
    data |= {f"projects/{enc(PROJECT)}/merge_requests/{k}": v for k, v in mrs.items()}
    data |= {f"projects/{enc(PROJECT)}/issues/{k}": {"iid": k, "labels": ["feature"], "description": v}
             for k, v in issues.items()}
    data[ledgers_path()] = [{"iid": 40 + i, "title": "합성", "state": "opened", "labels": ["ledger"],
                             "description": b} for i, b in enumerate([ledger()] if ledgers is None else ledgers)]
    data[doc_mrs_path()] = DOC_MRS
    return data


def other_doc_responses(project: str) -> dict:
    data = responses()
    return data | {ledgers_path(project): data[ledgers_path()], doc_mrs_path(project): data[doc_mrs_path()]}


class FakeWorld:
    """임시 폴더에 가짜 glab, 합성 과제 설정, 실행 폴더를 둔다."""

    def __init__(self, tmp: str, ledger_repo: bool = True) -> None:
        self.root = Path(tmp)
        self.bin = self.root / "bin"
        self.bin.mkdir(parents=True)
        source = self.root / "fake_glab_source.py"
        source.write_text(FAKE_GLAB, encoding="utf-8")
        # Windows에서도 실제 glab이 아니라 대역이 불리게 실행 파일로 만든다.
        self.glab = make_cli(self.bin, "glab", source)
        self.log = self.root / "glab-args.log"
        self.log.touch()
        self.responses = self.root / "responses.json"
        toml = self.root / "project.toml"
        toml.write_text(f'[git]\nhost = "gitlab.example"\ngroup = "{GROUP}"\n'
                        + ('ledger_repo = "doc"\n' if ledger_repo else ""), encoding="utf-8")
        gitconfig = self.root / "gitconfig"
        gitconfig.write_text(f"[project]\n\tconfig = {toml}\n", encoding="utf-8")
        self.work = self.root / "work"
        self.work.mkdir()
        self.out = self.root / "run"
        self.env = os.environ | {"FAKE_GLAB_LOG": str(self.log), "FAKE_GLAB_RESPONSES": str(self.responses),
                                 "GIT_CONFIG_GLOBAL": str(gitconfig), "GIT_CONFIG_NOSYSTEM": "1",
                                 "PATH": f"{self.bin}{os.pathsep}{os.environ.get('PATH', '')}"}

    def run(self, *args: str, path: str | None = None, data: dict | None = None) -> subprocess.CompletedProcess:
        self.responses.write_text(json.dumps(responses() if data is None else data, ensure_ascii=False),
                                  encoding="utf-8")
        env = self.env if path is None else self.env | {"PATH": path}
        return subprocess.run([sys.executable, str(CHECKS / "draft_gate.py"), *args], cwd=self.work, env=env,
                              capture_output=True, text=True, encoding="utf-8")

    def fetch(self, *extra: str, mr_ref: str = f"{PROJECT}!6", **kw) -> subprocess.CompletedProcess:
        return self.run("--mr", mr_ref, "--out", str(self.out), "--host", "gitlab.example", *extra, **kw)

    def calls(self) -> list[list[str]]:
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def snapshots(self) -> list[Path]:
        return sorted(self.out.glob("gate-*.json")) if self.out.exists() else []


def make_clone(root: Path) -> tuple[Path, str, str]:
    """두 커밋(조상 → 자손)이 있는 합성 git 저장소."""
    clone = root / "clone"
    clone.mkdir()
    git = ["git", "-C", str(clone), "-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid",
           "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false"]
    subprocess.run(git + ["init", "-q"], check=True)
    shas = []
    for n in (1, 2):
        (clone / "f.txt").write_text(str(n), encoding="utf-8")
        subprocess.run(git + ["add", "f.txt"], check=True)
        subprocess.run(git + ["commit", "-q", "-m", f"c{n}"], check=True)
        shas.append(subprocess.run(git + ["rev-parse", "HEAD"], capture_output=True, text=True,
                                   check=True).stdout.strip())
    return clone, shas[0], shas[1]


# ---------------------------------------------------------------- 갈음 사례

def sub_line(ancestor: str = HEAD, child: str = OTHER, dash: str = "—") -> str:
    return f'갈음: !5 head {ancestor} ⊂ !6 head {child} {dash} 사용자 2026-01-01 "합성 승인"'


def sub_ledger(subs=None, child_rel: str = "같음", child_value: str = "통과") -> str:
    return ledger(
        works=[work(f"{REPO}#5", "!5"), work(f"{REPO}#6", "!6", depends=f"{REPO}#5")],
        rows=[row("F-AB-01-AC1", OTHER), row("F-AB-01-AC2", OTHER, child_value)],
        mrs=[mrrow("!5", OTHER, "갈음"), mrrow("!6", OTHER, child_rel)],
        subs=(sub_line(),) if subs is None else subs,
    )


def sub_snapshot(body: str | None = None, depends: bool = True, exit_code: int = 0, child_head: str = OTHER) -> dict:
    issues = {5: issue_body("F-AB-01-AC1"),
              6: issue_body("F-AB-01-AC2", extra=f"depends_on: {REPO}#5" if depends else "depends_on: 없음")}
    return snapshot([body or sub_ledger()], issues, mr(5, HEAD, "Closes #5"),
                    {"6": mr(6, child_head, "Closes #6")},
                    [{"ancestor": HEAD, "descendant": child_head, "exit": exit_code}])


class DraftGateTest(unittest.TestCase):
    def test_f_pl_03_ac12_gate_pass_same_head(self) -> None:
        body = ledger(rows=[row(f"F-AB-01-AC{n}") for n in (1, 2, 3)])
        code, out = gate(snapshot([body], {5: issue_body("F-AB-01-AC1", "F-AB-01-AC2", "F-AB-01-AC3")}))
        lines = out.splitlines()
        self.assertEqual(code, 0, out)
        self.assertEqual(lines[0], f"[draft-gate] MR {PROJECT}!6 head {HEAD} 대상 dev (기본 dev) 상태 opened "
                                   "draft true 파이프라인 success")
        self.assertRegex(lines[1], r"^\[draft-gate\] 스냅숏 sha256 [0-9a-f]{64} 받은 시각 2026-01-01T00:00:00Z "
                                   r"받을 때 harness 0{40}$")
        self.assertEqual(lines[2], f"[draft-gate] glab /synthetic/glab (glab 0.0.0 (synthetic)) / 원장 저장소 {DOC} "
                                   "(설정 [git] ledger_repo)")
        self.assertEqual(lines[3], f"[draft-gate] 닫는 issue {REPO}#5 유형 feature, 판정 AC 3개")
        self.assertEqual(lines[4], f"[draft-gate] 원장 {DOC}#40 (형식 2): 판정 행 3, 면제 0, 관계 같음")
        self.assertEqual(lines[-2], "[draft-gate] 결과: 통과")
        self.assertEqual(lines[-1], draft_gate.LIMIT)
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp)
            result = world.fetch()
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn(f"원장 저장소 {GROUP}/doc (설정 [git] ledger_repo)", result.stdout)
            other = FakeWorld(str(world.root / "second"))
            result = other.fetch("--ledgers-in", "other/ledgers", data=other_doc_responses("other/ledgers"))
            self.assertIn("원장 저장소 other/ledgers (--ledgers-in)", result.stdout)

    def test_f_pl_03_ac13_head_mismatch(self) -> None:
        cases_1 = {
            "head가 MR별 표에 없음": ledger(rows=[row("F-AB-01-AC1", THIRD)]),
            "같은 저장소 다른 MR head뿐": ledger(rows=[row("F-AB-01-AC1", OTHER)],
                                          mrs=[mrrow(), mrrow("!7", OTHER)]),
            "같음인데 판정 head ≠ MR head": ledger(rows=[row("F-AB-01-AC1", OTHER)], mrs=[mrrow(head=OTHER)]),
        }
        for name, body in cases_1.items():
            with self.subTest(case=name):
                code, out = gate(snapshot([body]))
                self.assertEqual(code, 1, out)
        code, out = gate(snapshot([ledger(rows=[row("F-AB-01-AC1", THIRD)])]))
        self.assertIn(f"`F-AB-01-AC1`: head {THIRD}", out)
        two = [ledger(), ledger(works=[work(f"{REPO}#5")], rows=[], mrs=[mrrow(head=OTHER)])]
        code, out = gate(snapshot(two))
        self.assertEqual(code, 1, out)
        self.assertIn("원장마다 !6의 판정 head가 다릅니다 (G10)", out)
        for name, cell in {"7자": HEAD[:7], "대문자": HEAD.upper()}.items():
            with self.subTest(case=name):
                self.assertEqual(gate(snapshot([ledger(rows=[row("F-AB-01-AC1", cell)])]))[0], 2)
        body = ledger(rows=[row("F-AB-01-AC1", f"{HEAD}, {OTHER}")], mrs=[mrrow(), mrrow("!3", OTHER, repo="repo-b")])
        code, out = gate(snapshot([body]))
        self.assertEqual(code, 0, out)

    def test_f_pl_03_ac14_judgement_cells(self) -> None:
        for name, (rows, reason) in {
            "실패": ([row("F-AB-01-AC1", value="실패")], "판정 실패 (G5)"),
            "면제 없는 미확인": ([row("F-AB-01-AC1", value="미확인")], "미확인이고 판정 head"),
            "면제 없는 빈 판정": ([row("F-AB-01-AC1", "", value="")], "빈 판정이고 판정 head"),
            "통과인데 측정값 빈 칸": ([row("F-AB-01-AC1", result="")], "통과인데 측정값·결과 칸이 비었습니다 (G7)"),
        }.items():
            with self.subTest(case=name):
                code, out = gate(snapshot([ledger(rows=rows)]))
                self.assertEqual(code, 1, out)
                self.assertIn(reason, out)
        waived = waiver_table(["`F-AB-01-AC1`", HEAD, "2026-01-01", '"합성 면제"'])
        code, out = gate(snapshot([ledger(rows=[row("F-AB-01-AC1", value="미확인")], waivers=waived)]))
        self.assertEqual(code, 0, out)
        self.assertIn("면제 1", out)
        self.assertEqual(gate(snapshot([ledger(rows=[row("F-AB-01-AC1", value="통과(면제)")])]))[0], 2)
        no_verdict = ledger(rows=[row("F-AB-01-AC1")[:5]], judge_head=JUDGE_HEAD[:5])
        self.assertEqual(gate(snapshot([no_verdict]))[0], 2)

    # F-PL-12-AC6: `통과` 행의 증거 칸(G7 확장). 원장 fixture는 모두 합성 값이다.
    def test_f_pl_12_ac6_pass_with_code_and_link(self) -> None:
        for name, result in {"#note_ 링크": RESULT, "http 주소": "합성 결과 http://gitlab.example/x"}.items():
            with self.subTest(case=name):
                code, out = gate(snapshot([ledger(rows=[row("F-AB-01-AC1", result=result)])]))
                self.assertEqual(code, 0, out)
                self.assertNotIn("(G7)", out)

    def test_f_pl_12_ac6_result_text_without_link(self) -> None:
        code, out = gate(snapshot([ledger(rows=[row("F-AB-01-AC1", result="실행자 보고: 모두 통과")])]))
        self.assertEqual(code, 1, out)
        self.assertIn("`F-AB-01-AC1`: 통과인데 측정값·결과 칸에 링크(`http`·`#note_`)가 없습니다 (G7)", out)

    def test_f_pl_12_ac6_blank_code_span_and_bare_note_rejected(self) -> None:
        cases = {"공백만 든 백틱": (row("F-AB-01-AC1", cmd="` `"), "코드 표기(백틱)가 없습니다 (G7)"),
                 "번호 없는 #note_": (row("F-AB-01-AC1", result="[보고](#note_)"), "링크(`http`·`#note_`)가 없습니다 (G7)"),
                 "주소 없는 http://": (row("F-AB-01-AC1", result="http:// 뒤 없음"), "링크(`http`·`#note_`)가 없습니다 (G7)")}
        for name, (bad, reason) in cases.items():
            with self.subTest(case=name):
                code, out = gate(snapshot([ledger(rows=[bad])]))
                self.assertEqual(code, 1, out)
                self.assertIn(reason, out)

    def test_f_pl_12_ac6_command_cell_empty(self) -> None:
        code, out = gate(snapshot([ledger(rows=[row("F-AB-01-AC1", cmd="")])]))
        self.assertEqual(code, 1, out)
        self.assertIn("`F-AB-01-AC1`: 통과인데 재현 명령 또는 시나리오 칸이 비었습니다 (G7)", out)

    def test_f_pl_12_ac6_command_text_only_with_note_link(self) -> None:
        body = ledger(rows=[row("F-AB-01-AC1", cmd="구현자가 테스트를 돌림", result="[보고](#note_7)")])
        code, out = gate(snapshot([body]))
        self.assertEqual(code, 1, out)
        self.assertIn("`F-AB-01-AC1`: 통과인데 재현 명령 또는 시나리오 칸에 코드 표기(백틱)가 없습니다 (G7)", out)
        self.assertNotIn("링크(`http`·`#note_`)가 없습니다", out)

    def test_f_pl_12_ac6_judge_head_differs_from_mr_head(self) -> None:
        body = ledger(rows=[row("F-AB-01-AC1", OTHER)], mrs=[mrrow(head=OTHER)])
        code, out = gate(snapshot([body]))
        self.assertEqual(code, 1, out)
        self.assertIn(f"판정 head {OTHER} ≠ MR head {HEAD} (G10)", out)
        self.assertNotIn("(G7)", out)

    def test_f_pl_03_ac15_waiver_format_and_head(self) -> None:
        def body(*waiver: str, section: bool = True) -> str:
            text = ledger(rows=[row("F-AB-01-AC1", value="미확인")], waivers=waiver_table(list(waiver)))
            return text if section else text.replace("### 면제", "### 면제 아님")
        good = ["`F-AB-01-AC1`", HEAD, "2026-01-01", '"합성 면제"']
        for name, waiver in {
            "날짜 슬래시": [good[0], good[1], "2026/11/18", good[3]],
            "빈 문구": [good[0], good[1], good[2], '""'],
            "자리표시자 문구": [good[0], good[1], good[2], '"<문구>"'],
            "head 7자": [good[0], HEAD[:7], good[2], good[3]],
            "판정 표에 없는 AC": ["`F-AB-01-AC9`", good[1], good[2], good[3]],
        }.items():
            with self.subTest(case=name):
                self.assertEqual(gate(snapshot([body(*waiver)]))[0], 2)
        self.assertEqual(gate(snapshot([body(*good, section=False)]))[0], 2)
        code, out = gate(snapshot([body(good[0], OLD, good[2], good[3])]))
        self.assertEqual(code, 1, out)
        self.assertIn("면제한 head가 판정 head와 다름", out)

    def test_f_pl_03_ac16_substitution(self) -> None:
        code, out = gate(sub_snapshot())
        self.assertEqual(code, 0, out)
        self.assertIn("관계 갈음", out)
        wrong_ancestor = HEAD[:-1] + "f"
        cases_1 = {
            "A2 조상 SHA 한 글자": sub_snapshot(sub_ledger((sub_line(wrong_ancestor),))),
            "A3 자손 SHA ≠ 자손 head": sub_snapshot(sub_ledger((sub_line(child=THIRD),))),
            "A4 조상 아님": sub_snapshot(exit_code=1),
            "A5 depends_on 없음": sub_snapshot(depends=False),
            "A6 자손 판정 실패": sub_snapshot(sub_ledger(child_value="실패")),
            "A6 자손도 갈음": sub_snapshot(sub_ledger(child_rel="갈음")),
        }
        for name, snap in cases_1.items():
            with self.subTest(case=name):
                code, out = gate(snap)
                self.assertEqual(code, 1, out)
        cases_2 = {
            "갈음 줄 없음": sub_snapshot(sub_ledger(())),
            "— 대신 -": sub_snapshot(sub_ledger((sub_line(dash="-"),))),
            "SHA 39자": sub_snapshot(sub_ledger((sub_line(HEAD[:39]),))),
            "같은 조상 갈음 줄 둘": sub_snapshot(sub_ledger((sub_line(), sub_line()))),
        }
        for name, snap in cases_2.items():
            with self.subTest(case=name):
                self.assertEqual(gate(snap)[0], 2)
        with tempfile.TemporaryDirectory() as tmp:
            self.fetch_substitution_cases(tmp)

    def fetch_substitution_cases(self, tmp: str) -> None:
        world = FakeWorld(tmp)
        clone, first, second = make_clone(world.root)
        body = sub_ledger().replace(HEAD, first).replace(OTHER, second)
        issues = {5: issue_body("F-AB-01-AC1"), 6: issue_body("F-AB-01-AC2", extra=f"depends_on: {REPO}#5")}
        data = responses([body], issues, {5: raw_mr(5, first, "Closes #5"), 6: raw_mr(6, second, "Closes #6")})
        result = world.fetch("--clone", str(clone), mr_ref=f"{PROJECT}!5", data=data)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        wrong = first[:-1] + ("0" if first[-1] != "0" else "1")  # clone에 없는 조상 SHA: exit 2가 아니라 A2의 exit 1
        world.out = world.root / "run-a2"
        bad_line = responses([body.replace(f"!5 head {first}", f"!5 head {wrong}")], issues,
                             {5: raw_mr(5, first, "Closes #5"), 6: raw_mr(6, second, "Closes #6")})
        result = world.fetch("--clone", str(clone), mr_ref=f"{PROJECT}!5", data=bad_line)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("(A2)", result.stdout)
        world.out = world.root / "run"
        result = world.fetch(mr_ref=f"{PROJECT}!5", data=data)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("--clone", result.stdout)
        missing = responses([body], issues, {5: raw_mr(5, OLD, "Closes #5"), 6: raw_mr(6, second, "Closes #6")})
        result = world.fetch("--clone", str(clone), mr_ref=f"{PROJECT}!5", data=missing)
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("git fetch", result.stdout)
        world.out = world.root / "run-same"  # 같은 초에 받으면 스냅숏 이름이 겹친다
        result = world.fetch()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_f_pl_03_ac17_mr_to_ledgers(self) -> None:
        a = ledger()
        b = ledger(works=[work(f"{REPO}#5")], rows=[], mrs=[mrrow("!9", OTHER)])
        c = ledger(works=[work("repo-z#1", "!1")], rows=[], mrs=[mrrow("!1", OTHER, repo="repo-z")])
        code, out = gate(snapshot([a, b, c]))
        self.assertEqual(code, 1, out)
        self.assertIn(f"{DOC}#41", out)
        b_fixed = ledger(works=[work(f"{REPO}#5")], rows=[], mrs=[mrrow()])
        code, out = gate(snapshot([a, b_fixed, c]))
        self.assertEqual(code, 0, out)
        self.assertNotIn(f"{DOC}#42", out)
        self.assertEqual(gate(snapshot(the_mr=mr(milestone=None)))[0], 1)
        self.assertEqual(gate(snapshot([c]))[0], 1)
        self.assertEqual(gate(snapshot([a.replace("## 일감", "## 일감 아님")]))[0], 2)

    def test_f_pl_03_ac18_target_and_pipeline(self) -> None:
        for name, the_mr in {
            "대상 ≠ 기본": mr(target_branch="main"),
            "파이프라인 failed": mr(head_pipeline={"sha": HEAD, "status": "failed"}),
            "파이프라인 running": mr(head_pipeline={"sha": HEAD, "status": "running"}),
            "파이프라인 sha ≠ head": mr(head_pipeline={"sha": OTHER, "status": "success"}),
        }.items():
            with self.subTest(case=name):
                self.assertEqual(gate(snapshot(the_mr=the_mr))[0], 1)
        code, out = gate(snapshot(the_mr=mr(head_pipeline=None)))
        self.assertEqual(code, 0, out)
        self.assertIn("파이프라인 없음", out)

    def test_f_pl_03_ac19_snapshot_replay_identical(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp)
            fetched = world.fetch()
            self.assertEqual(fetched.returncode, 0, fetched.stdout + fetched.stderr)
            files = world.snapshots()
            self.assertEqual(len(files), 1)
            snap = json.loads(files[0].read_text(encoding="utf-8"))
            self.assertTrue(set(draft_gate.SNAPSHOT_V2_KEYS) | {"snapshot_version"} <= set(snap))
            self.assertEqual(snap["glab"], {"path": os.path.realpath(world.glab), "version": "glab 0.0.0-fake (synthetic)"})
            self.assertEqual(snap["ledgers_source"], {"project": f"{GROUP}/doc", "from": "설정 [git] ledger_repo"})
            before = len(world.calls())
            empty = world.root / "empty-path"
            empty.mkdir()
            for path in (None, str(empty)):
                replay = world.run("--from-snapshot", str(files[0]), path=path)
                self.assertEqual(replay.returncode, fetched.returncode)
                self.assertEqual(replay.stdout.encode("utf-8"), fetched.stdout.encode("utf-8"))
            self.assertEqual(len(world.calls()), before)
            other = FakeWorld(str(world.root / "second"))
            fetched = other.fetch("--ledgers-in", "other/ledgers", data=other_doc_responses("other/ledgers"))
            snap = json.loads(other.snapshots()[0].read_text(encoding="utf-8"))
            self.assertEqual(snap["ledgers_source"], {"project": "other/ledgers", "from": "--ledgers-in"})
            now = datetime.now(timezone.utc)
            for s in range(0, 30):
                stamp = (now + timedelta(seconds=s)).strftime("%Y%m%dT%H%M%SZ")
                (world.out / f"gate-{REPO}-6-{stamp}.json").touch()
            count = len(world.snapshots())
            result = world.fetch()
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertEqual(len(world.snapshots()), count)

    def test_f_pl_03_ac20_glab_failure_and_get_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp, ledger_repo=False)
            result = world.fetch()
            self.assertEqual(result.returncode, 2)
            self.assertIn("ledger_repo", result.stdout)
            self.assertEqual(world.calls(), [])
        empty_ok = responses()
        cases = {
            "glab 없음": dict(path="EMPTY"),
            "glab exit 1": dict(data=empty_ok | {f"projects/{enc(PROJECT)}/issues/5": {"__exit__": 1}}),
            "JSON 아님": dict(data=empty_ok | {f"projects/{enc(PROJECT)}/merge_requests/6": {"__raw__": "<html>"}}),
        }
        for name, kw in cases.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                world = FakeWorld(tmp)
                if kw.get("path") == "EMPTY":
                    (world.root / "empty").mkdir()
                    kw = {"path": str(world.root / "empty")}
                result = world.fetch("--ledgers-in", DOC, **kw)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn("glab", result.stdout)
                self.assertEqual(world.snapshots(), [])
                self.assert_get_only(world.calls())
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp)
            self.assertEqual(world.fetch().returncode, 0)
            self.assert_get_only(world.calls())

    def assert_get_only(self, calls: list[list[str]]) -> None:
        forbidden = {"-X", "--method", "-f", "-F", "--field", "--raw-field", "--input"}
        self.assertEqual([c for c in calls if forbidden & set(c)], [])
        self.assertLessEqual(sum(c == ["--version"] for c in calls), 1)
        self.assertEqual([c for c in calls if c != ["--version"] and c[0] != "api"], [])
        if calls:
            self.assertEqual(calls[0], ["--version"])

    def test_f_pl_03_ac21_ledger_format_errors(self) -> None:
        cases = {
            "판정 표 절 없음": ledger().replace("## AC 판정 표 (정본)", "## 판정"),
            "MR별 절 없음": ledger().replace("### MR별 판정 head", "### MR"),
            "관계 자손": ledger(mrs=[mrrow(rel="자손")]),
            "범위 행": ledger(rows=[row("F-AB-01-AC1"), ["`F-AB-01-AC1`~`AC3`", "테스트", "x", "y", HEAD, "통과"]]),
            "묶음 행": ledger(rows=[row("F-AB-01-AC1"), ["`F-AB-01-AC5` 외", "테스트", "x", "y", HEAD, "통과"]]),
            "원장 형식: 3": ledger(first="원장 형식: 3"),
        }
        for name, body in cases.items():
            with self.subTest(case=name):
                self.assertEqual(gate(snapshot([body]))[0], 2)
        body = ledger(rows=[row("F-AB-01-AC1", value="실패"), ["`F-AB-01-AC1`~`AC3`", "테스트", "x", "y", HEAD, "통과"]])
        code, out = gate(snapshot([body]))
        self.assertEqual(code, 2, out)
        self.assertIn("범위·묶음 금지", out)
        self.assertIn("판정 실패 (G5)", out)

    def test_f_pl_03_ac28_one_ledger_rows_by_issue(self) -> None:
        a_rows = [row(f"F-AB-01-AC{n}") for n in (1, 2, 3)]
        b_rows = [row(f"F-AB-02-AC{n}", "", "") for n in (1, 2)]
        issues = {5: issue_body("F-AB-01-AC1", "F-AB-01-AC2", "F-AB-01-AC3"), 7: issue_body("F-AB-02-AC1", "F-AB-02-AC2")}
        works = [work(f"{REPO}#5", "!6"), work(f"{REPO}#7", "!8", feature="F-AB-02")]
        mrs = [mrrow(), mrrow("!8", OTHER)]
        mr_b = mr(8, OTHER, "Closes #7")
        for rows in (a_rows + b_rows, [b_rows[1], a_rows[2], b_rows[0], a_rows[0], a_rows[1]]):
            body = ledger(works=works, rows=rows, mrs=mrs)
            with self.subTest(order=[r[0] for r in rows]):
                self.assertEqual(gate(snapshot([body], issues))[0], 0)
                code, out = gate(snapshot([body], issues, mr_b))
                self.assertEqual(code, 1, out)
                self.assertIn("F-AB-02-AC1", out)

    def test_f_pl_03_ac29_rows_from_closing_issue(self) -> None:
        self.assertEqual(gate(snapshot(issues={5: issue_body("F-AB-01-AC1", "F-AB-01-AC2")}))[0], 1)
        self.assertEqual(gate(snapshot(the_mr=mr(closes="")))[0], 1)
        self.assertEqual(gate(snapshot([ledger(rows=[])], {5: issue_body()}))[0], 1)
        two = [ledger(), ledger(works=[work(f"{REPO}#5")], rows=[row("F-AB-01-AC1")], mrs=[mrrow()])]
        self.assertEqual(gate(snapshot(two))[0], 2)
        chore_table = ledger(works=[work(kind="chore", feature="-")], rows=[])
        self.assertEqual(gate(snapshot([chore_table], {5: issue_body()}))[0], 2)
        both = ledger(works=[work(), work(f"{REPO}#7")],
                      rows=[row("F-AB-01-AC1"), row("F-AB-01-AC2"), row("F-AB-01-AC3", "", "")])
        issues = {5: issue_body("F-AB-01-AC1", "F-AB-01-AC2"), 7: issue_body("F-AB-01-AC2", "F-AB-01-AC3")}
        code, out = gate(snapshot([both], issues, mr(closes="Closes #5\nCloses #7")))
        self.assertEqual(code, 1, out)
        self.assertIn("F-AB-01-AC3", out)
        both = both.replace(f"| `F-AB-01-AC3` | 테스트 | {CMD} | {RESULT} |  |  |",
                            f"| `F-AB-01-AC3` | 테스트 | {CMD} | {RESULT} | {HEAD} | 통과 |")
        code, out = gate(snapshot([both], issues, mr(closes="Closes #5\nCloses #7")))
        self.assertEqual(code, 0, out)
        self.assertIn(f"닫는 issue {REPO}#5, {REPO}#7 유형 feature·feature, 판정 AC 3개", out)
        bugfix = ledger(works=[work(kind="bugfix", feature="-")], rows=[])
        self.assertEqual(gate(snapshot([bugfix], {5: issue_entry(5, issue_body(), ())}))[0], 0)
        chore_label = ledger(works=[], rows=[])
        self.assertEqual(gate(snapshot([chore_label], {5: issue_entry(5, issue_body(), ("chore",))}))[0], 0)

    def test_f_pl_03_ac30_replaced_and_format1(self) -> None:
        replaced = "대체됨: grp/doc#99\n" + ledger(rows=[row("F-AB-01-AC1", value="실패")])
        code, out = gate(snapshot([replaced, ledger()]))
        self.assertEqual(code, 0, out)
        self.assertIn(f"[draft-gate] 원장 {DOC}#40: 대체됨, 제외", out)
        for name, body in {"주석 안": "<!-- 대체됨: grp/doc#99 -->\n" + ledger(),
                           "줄 중간": ledger().replace("- 목표: 합성", "- 목표: 합성 대체됨: 아님")}.items():
            with self.subTest(case=name):
                code, out = gate(snapshot([body]))
                self.assertEqual(code, 0, out)
                self.assertNotIn("대체됨, 제외", out)
        old = "## 저장소별 일감\n\n" + md_table(["저장소", "issue", "MR", "상태"], [["repo-z", "#1", "!1", "QA"]]) + "\n"
        code, out = gate(snapshot([ledger(), old]))
        self.assertEqual(code, 0, out)
        old_related = old.replace("repo-z", REPO).replace("!1", "!6")
        self.assertEqual(gate(snapshot([ledger(), old_related]))[0], 2)

    def test_f_pl_03_ac31_snapshot_body_hash(self) -> None:
        snap = snapshot()
        snap["ledgers"][0]["description"] = snap["ledgers"][0]["description"].replace("합성", "합션", 1)
        code, out = gate(snap)
        self.assertEqual(code, 2, out)
        self.assertIn(f"원장 {DOC}#40", out)
        self.assertRegex(out.splitlines()[0], r"^\[draft-gate\] 스냅숏 sha256 [0-9a-f]{64}$")  # 실패 경로에도 머리 줄
        self.assertEqual(out.splitlines()[-1], draft_gate.LIMIT)
        snap = snapshot()
        snap["issues"]["5"]["description"] += " "
        code, out = gate(snap)
        self.assertEqual(code, 2, out)
        self.assertIn("issue #5", out)

    def test_f_pl_03_ac32_header_comment_copied(self) -> None:
        comment = "<!--\n원장 템플릿 머리 주석 (합성).\n- 대체됨: 줄은 주석 밖 줄 맨 앞일 때만 센다\n대체됨: grp/doc#1\n원장 형식: 2\n-->\n\n"
        code, out = gate(snapshot([comment + ledger()]))
        self.assertEqual(code, 0, out)
        self.assertIn("(형식 2)", out)
        self.assertNotIn("대체됨, 제외", out)
        self.assertEqual(gate(snapshot([comment + ledger(first="원장 형식: 3")]))[0], 2)
        body = comment + "## 저장소별 일감\n\n" + md_table(["저장소", "MR"], [[REPO, "!6"]]) + "\n"
        code, out = gate(snapshot([body]))
        self.assertEqual(code, 2, out)
        self.assertIn("(형식 1)", out)

    def test_f_pl_03_ac33_columns_by_header(self) -> None:
        rows = [row("F-AB-01-AC1"), row("F-AB-01-AC2", value="실패")]
        issues = {5: issue_body("F-AB-01-AC1", "F-AB-01-AC2")}
        base = gate(snapshot([ledger(rows=rows)], issues))
        order = [11, 3, 0, 5, 1, 2, 4, 6, 7, 8, 9, 10]
        work_head = ["비고"] + [WORK_COLUMNS[i] for i in order]
        works = [["합성"] + [work()[i] for i in order]]
        judge_order = [5, 4, 0, 3, 2, 1]
        judge_head = ["비고"] + [JUDGE_HEAD[i] for i in judge_order]
        shuffled_rows = [["합성"] + [r[i] for i in judge_order] for r in rows]
        issue_head = md_table(["확인 방법", "비고", "이 저장소의 증거", "AC ID"],
                              [["test_*", "합성", "테스트", f"`F-AB-01-AC{n}`"] for n in (1, 2)])
        shuffled = gate(snapshot([ledger(works=works, rows=shuffled_rows, work_head=work_head, judge_head=judge_head)],
                                 {5: issue_body(head=issue_head)}))
        self.assertEqual(base[0], 1, base[1])
        self.assertEqual(shuffled[0], base[0])
        self.assertEqual(without_sha(shuffled[1]), without_sha(base[1]))
        for name, body, iss in (
            ("일감 표", ledger(works=[w[:-1] for w in works], work_head=work_head[:-1]), None),
            ("판정 표", ledger(rows=[r[1:] for r in rows], judge_head=JUDGE_HEAD[1:]), issues),
            ("issue 표", ledger(rows=rows), {5: issue_body(head=md_table(["AC ID", "비고"], [["`F-AB-01-AC1`", "x"]]))}),
        ):
            with self.subTest(missing=name):
                self.assertEqual(gate(snapshot([body], iss))[0], 2)

    def test_f_pl_03_ac36_work_table_values(self) -> None:
        """원장 스키마(옛 G14·G15): `## 일감` 표 `상태`·`MR` 칸 값. 첫 행(통과 조건)은 두고 둘째 행의 칸만 바꾼다."""
        def second(state: str = "QA", mr_cell: str = "-") -> list[str]:
            return work(issue=f"{REPO}#9", mr=mr_cell, feature="F-AB-02")[:9] + [state, "-", ""]

        def run(*cells: str) -> tuple[int, str, int]:
            body = ledger(works=[work(), second(*cells)])
            line = next(n for n, text in enumerate(body.splitlines(), 1) if f"{REPO}#9" in text)
            code, out = gate(snapshot([body]))
            return code, out, line

        code, out, line = run("진행")
        self.assertEqual(code, 2, out)
        self.assertIn(f"일감 표 {line}행", out)
        self.assertIn("`진행`", out)
        self.assertIn("결과: 입력 오류 1건", out)
        code, out, line = run("QA", "project-flow!8")
        self.assertEqual(code, 2, out)
        self.assertIn(f"일감 표 {line}행", out)
        self.assertIn("`project-flow!8`", out)
        code, out, line = run("진행", "project-flow!8")
        self.assertEqual(code, 2, out)
        self.assertIn("결과: 입력 오류 2건", out)
        self.assertEqual(sum(f"일감 표 {line}행" in text for text in out.splitlines()), 2)
        for case in (("멈춤", "-"), ("QA", "!12"), ("QA", "-")):
            with self.subTest(cells=case):
                code, out, _ = run(*case)
                self.assertEqual(code, 0, out)
        for state in ("대기", "구현", "검수", "MR", "구동", "QA", "Ready", "merge", "멈춤"):
            with self.subTest(state=state):
                code, out, _ = run(state)
                self.assertEqual(code, 0, out)



# ---------------------------------------------------------------- 원장 스키마 블록 (F-PL-11 3.4, AC5)

STATE_LINE = "## 일감 | 상태 | 대기 / 구현 / 검수 / MR / 구동 / QA / Ready / merge / 멈춤"
RELATION_LINE = "### MR별 판정 head | 관계 | 같음 / 갈음"


class LedgerSchemaTest(unittest.TestCase):
    """원장 템플릿 사본의 스키마 블록으로 게이트를 돌린다. 원장·값은 합성이다."""

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.original = draft_gate.TEMPLATE.read_text(encoding="utf-8")
        self.assertIn(STATE_LINE, self.original)
        self.assertIn(RELATION_LINE, self.original)

    def gate_with(self, template: str, body: str) -> tuple[int, str]:
        path = Path(self.tmp.name, "milestone-ledger.md")
        path.write_text(template, encoding="utf-8")
        with mock.patch.object(draft_gate, "TEMPLATE", path):
            return gate(snapshot([body]))

    def with_block3(self) -> str:
        block2 = self.original[self.original.index("스키마 2:"):self.original.index("-->")]
        block3 = block2.replace("스키마 2:", "스키마 3:").replace(STATE_LINE, STATE_LINE + " / 보류")
        return self.original.replace("-->", block3 + "-->", 1)

    def test_f_pl_11_ac5_a_new_format_block_adds_state(self) -> None:
        held = [work()[:9] + ["보류", "-", ""]]
        code, out = self.gate_with(self.with_block3(), ledger(works=held, first="원장 형식: 3"))
        self.assertEqual(code, 0, out)
        self.assertIn("(형식 3)", out)
        code, out = self.gate_with(self.with_block3(), ledger(works=held))
        self.assertEqual(code, 2, out)
        self.assertIn("`보류`", out)
        self.assertIn("원장 스키마", out)

    def test_f_pl_11_ac5_b_relation_value_differs_from_code(self) -> None:
        template = self.original.replace(RELATION_LINE, RELATION_LINE + " / X")
        code, out = self.gate_with(template, ledger())
        self.assertEqual(code, 2, out)
        self.assertIn("게이트 동작 값", out)

    def test_f_pl_11_ac5_c_no_schema_block(self) -> None:
        block2 = self.original[self.original.index("스키마 2:"):self.original.index("-->")]
        code, out = self.gate_with(self.original.replace(block2, ""), ledger())
        self.assertEqual(code, 2, out)
        self.assertIn("`스키마 2:` 블록이 없습니다", out)
        self.assertEqual(self.gate_with(self.original, ledger())[0], 0)  # 대조: 블록이 있으면 통과

    def test_f_pl_11_ac5_d_relation_cell_message_lists_values(self) -> None:
        code, out = self.gate_with(self.original, ledger(mrs=[mrrow(rel="자손")]))
        self.assertEqual(code, 2, out)
        line = next(x for x in out.splitlines() if "`자손`" in x)
        self.assertIn("같음", line)
        self.assertIn("갈음", line)

    def test_f_pl_11_ac5_e_unknown_and_reordered_columns_pass_missing_format_line_fails(self) -> None:
        order = [11, 3, 0, 5, 1, 2, 4, 6, 7, 8, 9, 10]
        work_head = ["비고"] + [WORK_COLUMNS[i] for i in order]
        works = [["합성"] + [work()[i] for i in order]]
        judge_order = [5, 4, 0, 3, 2, 1]
        judge_head = ["비고"] + [JUDGE_HEAD[i] for i in judge_order]
        rows = [["합성"] + [row("F-AB-01-AC1")[i] for i in judge_order]]
        body = ledger(works=works, rows=rows, work_head=work_head, judge_head=judge_head)
        code, out = self.gate_with(self.original, body)
        self.assertEqual(code, 0, out)
        no_line = ledger().replace("원장 형식: 2\n", "", 1)
        self.assertNotIn("원장 형식:", no_line)
        code, out = self.gate_with(self.original, no_line)
        self.assertEqual(code, 2, out)
        self.assertIn("(형식 1): 일감 표 오류", out)  # 형식 줄이 없으면 형식 1로 읽어 옛 일감 절을 찾는다
        self.assertIn("`## 저장소별 일감` 절이 없습니다", out)



# ---------------------------------------------------------------- A5 사슬 (F-PL-03 10.1, AC41·AC42)
# 조상 !5가 #1을 닫고 자손 !6이 #3(또는 깊이 사례의 #100)을 닫는다. 본문·번호·SHA는 모두 합성 값이다.

def chain_ledger(child_issue: int = 3) -> str:
    return ledger(
        works=[work(f"{REPO}#1", "!5"), work(f"{REPO}#{child_issue}", "!6")],
        rows=[row("F-AB-01-AC1", OTHER), row("F-AB-01-AC2", OTHER)],
        mrs=[mrrow("!5", OTHER, "갈음"), mrrow("!6", OTHER)],
        subs=(sub_line(),),
    )


def middle(*depends: str) -> str:
    """사슬 중간 issue 본문. `depends`가 없으면 `depends_on:` 줄도 없다."""
    return "## 할 일\n\n합성 중간 issue\n\n## 실행\n\n" + "".join(f"depends_on: {d}\n" for d in depends)


def chain_issues(child_depends: str, middles: dict, child_issue: int = 3) -> dict:
    return {1: issue_body("F-AB-01-AC1"),
            child_issue: issue_body("F-AB-01-AC2", extra=f"depends_on: {child_depends}")} | middles


def chain_snapshot(issues: dict, child_issue: int = 3) -> dict:
    return snapshot([chain_ledger(child_issue)], issues, mr(5, HEAD, "Closes #1"),
                    {"6": mr(6, OTHER, f"Closes #{child_issue}")},
                    [{"ancestor": HEAD, "descendant": OTHER, "exit": 0}])


def deep_middles(levels: int) -> dict:
    """#100(깊이 0) → #101 → … → #(100+levels) → #1. 조상 issue #1은 깊이 levels+1에서 닿는다."""
    return {100 + k: middle(f"{REPO}#{100 + k + 1 if k < levels else 1}") for k in range(1, levels + 1)}


def glab_issue(n: int, description: str) -> dict:
    """10.1 외부 도구 출력 줄 형식(glab api projects/<id>/issues/<n> 응답의 키 이름·자료형, 값은 합성)."""
    return {"iid": n, "project_id": 1000, "description": description, "state": "opened"}


class ChainTest(unittest.TestCase):
    def test_f_pl_03_ac41_a5_chain(self) -> None:
        chain = chain_snapshot(chain_issues(f"{REPO}#2", {2: middle(f"{REPO}#1")}))
        code, out = gate(chain)
        self.assertEqual(code, 0, out)
        self.assertIn("관계 갈음", out)
        cases = {
            "사슬 끊김": (chain_issues(f"{REPO}#2", {2: middle()}), 1, "(A5)"),
            "순환": (chain_issues(f"{REPO}#2", {2: middle(f"{REPO}#3")}), 1, "(A5)"),
            "다른 저장소 항목만": (chain_issues("other#1", {}), 1, "(A5)"),
            "중간 #2가 스냅숏에 없음": (chain_issues(f"{REPO}#2", {}), 2, "스냅숏에 issue #2 없음, 다시 받으세요"),
            "직접 여럿 적음(#2 없음)": (chain_issues(f"{REPO}#2, {REPO}#1", {}), 0, "결과: 통과"),
        }
        for name, (issues, want, text) in cases.items():
            with self.subTest(case=name):
                code, out = gate(chain_snapshot(issues))
                self.assertEqual(code, want, out)
                self.assertIn(text, out)
        code, out = gate(chain_snapshot(chain_issues(f"{REPO}#101", deep_middles(19), 100), 100))
        self.assertEqual(code, 0, out)  # 조상 issue가 깊이 20
        code, out = gate(chain_snapshot(chain_issues(f"{REPO}#101", deep_middles(20), 100), 100))
        self.assertEqual(code, 2, out)  # 깊이 21이 필요
        self.assertIn(f"깊이 상한 {draft_gate.CHAIN_DEPTH}", out)
        broken = chain_snapshot(chain_issues(f"{REPO}#2", {2: middle()}))
        for snap in (chain, broken):
            with self.subTest(replay=snap["issues"]["2"]["description"]):
                self.assertEqual(gate(snap)[1].encode("utf-8"), gate(snap)[1].encode("utf-8"))

    def test_f_pl_03_ac42_chain_fetch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp)
            clone, first, second = make_clone(world.root)
            issue_path = f"projects/{enc(PROJECT)}/issues/"

            def fetch(name: str, middles: dict, child_depends: str, child_issue: int = 3):
                body = chain_ledger(child_issue).replace(HEAD, first).replace(OTHER, second)
                data = responses([body], chain_issues(child_depends, {}, child_issue),
                                 {5: raw_mr(5, first, "Closes #1"), 6: raw_mr(6, second, f"Closes #{child_issue}")})
                data |= {issue_path + str(n): reply for n, reply in middles.items()}
                world.out, _ = world.root / f"run-{name}", world.log.write_text("", encoding="utf-8")
                result = world.fetch("--clone", str(clone), mr_ref=f"{PROJECT}!5", data=data)
                gets = [c[-1] for c in world.calls() if c[0] == "api"]
                return result, {n: gets.count(issue_path + str(n)) for n in range(1, 130)}, gets

            result, count, _ = fetch("chain", {2: glab_issue(2, f"depends_on: {REPO}#1\n")}, f"{REPO}#2")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((count[1], count[2], count[3]), (1, 1, 1))
            snap_file = world.snapshots()[0]
            self.assertIn("2", json.loads(snap_file.read_text(encoding="utf-8"))["issues"])
            replay = world.run("--from-snapshot", str(snap_file))
            self.assertEqual(replay.stdout.encode("utf-8"), result.stdout.encode("utf-8"))

            stop = {2: glab_issue(2, f"depends_on: {REPO}#1, {REPO}#7\n"),
                    7: glab_issue(7, f"depends_on: {REPO}#1\n"), 8: glab_issue(8, f"depends_on: {REPO}#1\n")}
            result, count, _ = fetch("stop", stop, f"{REPO}#2, {REPO}#8")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual((count[2], count[7], count[8]), (1, 0, 0))  # 조상에 닿은 뒤 GET 0

            other = {2: glab_issue(2, f"depends_on: {REPO}#1\n")}
            result, count, gets = fetch("other", other, f"other#4, {REPO}#2")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(count[4], 0)
            self.assertEqual([g for g in gets if "other" in g], [])  # 다른 저장소 issue GET 0

            cycle = {2: glab_issue(2, f"depends_on: {REPO}#3\n")}
            result, count, _ = fetch("cycle", cycle, f"{REPO}#2")
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn("(A5)", result.stdout)
            self.assertEqual((count[2], count[3]), (1, 1))  # 순환에서도 issue마다 한 번

            deep = {n: glab_issue(n, middle(*[f"{REPO}#{n + 1 if n < 120 else 1}"])) for n in range(101, 121)}
            result, count, _ = fetch("deep", deep, f"{REPO}#101", child_issue=100)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn(f"깊이 상한 {draft_gate.CHAIN_DEPTH}", result.stdout)
            self.assertEqual([count[n] for n in range(101, 121)], [1] * 19 + [0])  # 깊이 20 중간 issue는 받지 않음
            replay = world.run("--from-snapshot", str(world.snapshots()[0]))
            self.assertEqual(replay.stdout.encode("utf-8"), result.stdout.encode("utf-8"))

            result, _, _ = fetch("get-fail", {2: {"__exit__": 1}}, f"{REPO}#2")
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn(f"{issue_path}2", result.stdout)
            self.assertEqual(world.snapshots(), [])


class ValueSourceTest(unittest.TestCase):
    """값 원본 하나 (F-PL-11 AC6): draft_gate.py에 원장 값 목록이 없고, harness/checks/에 fixed_tag.sh·stage_read.py 파일이 있다."""

    def test_f_pl_11_ac6_gate_code_has_no_value_lists(self) -> None:
        source = (CHECKS / "draft_gate.py").read_text(encoding="utf-8")
        self.assertNotIn('"Ready", "merge"', source)
        self.assertIn("구동 / QA / Ready / merge / 멈춤", draft_gate.TEMPLATE.read_text(encoding="utf-8"))  # 대조: 값은 블록에

    def test_f_pl_11_ac6_new_checks_exist(self) -> None:
        for name in ("fixed_tag.sh", "stage_read.py"):
            with self.subTest(name=name):
                self.assertTrue((CHECKS / name).is_file())


if __name__ == "__main__":
    unittest.main()
