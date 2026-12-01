"""F-PL-22 원장 검사·문서 MR의 합성 사례."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_draft_gate import (
    CHECKS, DOC_MRS, HEAD, MILESTONE, PROJECT, REPO, FakeWorld, doc_mr, doc_mrs_path,
    gate, issue_body, ledger, mrrow, responses, row, snapshot, without_sha, work,
)

AC = "F-AB-01-AC1"
LEGACY_NOTICE = "[draft-gate] G14·G15 판정 안 함 (스냅숏 판 1)"
BASE_PASS = (
    f"[draft-gate] MR {PROJECT}!6 head {HEAD} 대상 dev (기본 dev) 상태 opened draft true 파이프라인 success\n"
    f"[draft-gate] glab /synthetic/glab (glab 0.0.0 (synthetic)) / 원장 저장소 grp/doc (설정 [git] ledger_repo)\n"
    f"[draft-gate] 닫는 issue {REPO}#5 유형 feature, 판정 AC 1개\n"
    "[draft-gate] 원장 grp/doc#40 (형식 2): 판정 행 1, 면제 0, 관계 같음\n"
    "[draft-gate] 결과: 통과\n"
    "[draft-gate] 이 검사는 형식과 head 일치만 본다. 증거 내용·링크, 사용자 문구의 진위는 보지 않는다."
)
FIRST_AT = "2026-01-01T03:35:53+09:00"
SECOND_AT = "2026-01-01T03:35:54+09:00"
THIRD_AT = "2026-01-01T04:03:15+09:00"
FIRST = doc_mr(21, FIRST_AT, state="merged")
SECOND = doc_mr(22, SECOND_AT, ("docs", "deliverables"), draft=True)
THIRD = doc_mr(23, THIRD_AT, state="merged")


def v2(*args, docs=None, **kwargs) -> dict:
    snap = snapshot(*args, **kwargs)
    del snap["version"]
    return snap | {"snapshot_version": 2, "mode": "ledger", "short_path": None,
                   "doc_mrs": DOC_MRS if docs is None else docs}


def run_check(script: str, cwd: Path, *args: str, env=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(CHECKS / script), *args], cwd=cwd, env=env,
                          capture_output=True, text=True, encoding="utf-8")


def offline(root: Path, body: str, *args: str, env=None) -> subprocess.CompletedProcess:
    path = root / "ledger.md"
    path.write_text(body, encoding="utf-8")
    return run_check("draft_gate.py", root, "--ledger-file", str(path), *args, env=env)


def diagnostic_lines(stdout: str, text: str) -> list[str]:
    return [line for line in stdout.splitlines() if line.startswith("  - ") and text in line]


class LedgerFileTest(unittest.TestCase):
    def test_f_pl_22_ac1_valid_without_git_glab_or_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp)
            git = world.bin / "git"
            git.write_text(f'#!{sys.executable}\nfrom pathlib import Path\n'
                           f'Path({str(world.root / "git-called")!r}).touch()\n', encoding="utf-8")
            git.chmod(0o755)
            (world.root / "project.toml").write_text("invalid TOML", encoding="utf-8")
            body = "<!-- 원장 형식: 99 -->\n\n" + ledger()
            result = offline(world.work, body, env=world.env)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertEqual(world.calls(), [])
            self.assertFalse((world.root / "git-called").exists())
            self.assertEqual(offline(world.work, body, "--mr", f"{PROJECT}!6", env=world.env).returncode, 2)

    def test_f_pl_22_ac1_malformed_ledger_and_g7_match_snapshot(self):
        cases = [
            (ledger(mrs=[mrrow(head=f"`{HEAD}`")]), "head 40자", 2),
            (ledger(rows=[row(AC, head=f"`{HEAD}`")]), "head 칸은 40자", 2),
            (ledger().replace("| QA |", "| 진행 |"), "상태 칸", 2),
            (ledger(works=[work(mr="project-flow!8")]), "MR 칸", 2),
            (ledger(rows=[row(AC, value="통과?")]), "판정 칸", 2),
            (ledger(first=""), "원장 형식:", 2),
            (ledger(mrs=[mrrow(rel="같다")]), "관계 칸", 2),
            (ledger(works=[work(kind="invalid")]), "유형 칸", 2),
            (ledger().replace("갱신:", "잘못된 갱신:"), "다음 줄은", 2),
            (ledger().replace("### 면제", "### 면제 절 아님"), "면제` 절이 없습니다", 2),
            (ledger(rows=[row(AC, result="링크 없음")]), "(G7)", 1),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for body, diagnostic, expected in cases:
                with self.subTest(diagnostic=diagnostic):
                    result = offline(Path(tmp), body)
                    self.assertEqual(result.returncode, expected, result.stdout)
                    code, stdout = gate(v2([body]))
                    self.assertEqual(code, expected, stdout)
                    lines = diagnostic_lines(result.stdout, diagnostic)
                    self.assertEqual(len(lines), 1, result.stdout)
                    self.assertEqual(lines, diagnostic_lines(stdout, diagnostic))
            both = ledger(rows=[row(AC, result="링크 없음")]).replace("| QA |", "| 진행 |")
            self.assertEqual(offline(Path(tmp), both).returncode, 2)

    def test_f_pl_22_ac1_before_first_write_and_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            body = ledger(works=[], rows=[], mrs=[])
            self.assertEqual(offline(root, body).returncode, 0)
            body = body.replace("## 계획", "대체됨: doc#80\n\n## 계획")
            self.assertEqual(offline(root, body).returncode, 0)

            replaced = "대체됨: doc#80\n" + ledger()
            result = offline(root, replaced)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn("대체된 원장, 검사 제외", result.stdout)
            code, stdout = gate(v2([replaced, ledger()]))
            self.assertEqual(code, 0, stdout)
            self.assertIn("대체됨, 제외", stdout)

    def test_f_pl_22_ac3_issue_and_ac_coverage(self):
        acs = [f"F-AB-01-AC{i}" for i in range(1, 6)]
        rows = [row(ac) for ac in acs]
        works = [work(), work(f"{REPO}#7", mr="-")]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first, second = root / "first.md", root / "second.md"
            first.write_text(f"{REPO}#5\n\n" + issue_body(*acs[:3]), encoding="utf-8")
            second.write_text(f"# {REPO}#7\n\n" + issue_body(*acs[3:]), encoding="utf-8")
            args = ("--issue", str(first), "--issue", str(second))
            valid = offline(root, ledger(works=works, rows=rows), *args)
            self.assertEqual(valid.returncode, 0, valid.stdout)
            blank = offline(root, ledger(works=works, rows=[row(ac, head="", value="") for ac in acs]), *args)
            self.assertEqual(blank.returncode, 0, blank.stdout)
            missing_ac = offline(root, ledger(works=works, rows=rows[:-1]), *args)
            self.assertEqual(missing_ac.returncode, 1, missing_ac.stdout)
            self.assertIn(f"AC 행 없음 {acs[-1]} ({second})", missing_ac.stdout)
            missing_issue = offline(root, ledger(works=works[:1], rows=rows), *args)
            self.assertEqual(missing_issue.returncode, 1, missing_issue.stdout)
            self.assertIn(f"일감 행 없음 {REPO}#7 ({second})", missing_issue.stdout)
            second.write_text(f"{REPO}#7\n\n" + issue_body(*acs[3:]).replace("AC ID |", "잘못된 열 |"),
                              encoding="utf-8")
            malformed = offline(root, ledger(works=works, rows=rows[:-1]), *args)
            self.assertEqual(malformed.returncode, 2, malformed.stdout)
            self.assertIn("표에 열 `AC ID`이 없습니다", malformed.stdout)


class DocMrsTest(unittest.TestCase):
    def test_f_pl_22_ac4_first_mr_timestamp_and_state(self):
        cases = [
            ("opened", DOC_MRS, 0),
            ("merged", [FIRST, SECOND], 0),
            ("third only", [THIRD, SECOND], 1),
            ("same instant", [THIRD | {"created_at": SECOND_AT}, SECOND], 0),
            ("one second earlier", [THIRD | {"created_at": FIRST_AT}, SECOND], 0),
            ("same instant different offset", [THIRD | {"created_at": "2026-01-01T03:35:54+00:00"},
                                               SECOND | {"created_at": "2026-01-01T12:35:54+09:00"}], 0),
            ("three", [FIRST, SECOND, THIRD], 0),
            ("first missing", [SECOND, THIRD], 1),
            ("first closed", [FIRST | {"state": "closed"}, SECOND], 1),
            ("second only", [SECOND], 1),
        ]
        for name, docs, expected in cases:
            with self.subTest(case=name):
                code, out = gate(v2(docs=docs))
                self.assertEqual(code, expected, out)
                self.assertEqual(out.count("(G14)"), expected, out)
                self.assertNotIn("(G15)", out)
                if expected:
                    self.assertIn(f"문서 MR에 마일스톤 {MILESTONE}가 걸렸는지 보세요", out)

    def test_f_pl_22_ac4_second_mr_label_state_and_draft(self):
        cases = [
            ("없음", [FIRST]),
            ("여럿", [FIRST, SECOND, SECOND | {"iid": 24}]),
            ("상태 merged", [FIRST, SECOND | {"state": "merged"}]),
            ("상태 closed", [FIRST, SECOND | {"state": "closed"}]),
            ("Draft 아님", [FIRST, SECOND | {"draft": False}]),
            ("없음", [FIRST, SECOND | {"labels": ["docs"]}, THIRD]),
        ]
        for reason, docs in cases:
            with self.subTest(reason=reason, docs=len(docs)):
                code, out = gate(v2(docs=docs))
                self.assertEqual(code, 1, out)
                self.assertEqual(out.count("(G15)"), 1, out)
                self.assertEqual(out.count("(G14)"), 1, out)
                self.assertIn("G14 판정 못 함 (G15 실패) (G14)", out)
                self.assertIn(reason, diagnostic_lines(out, "(G15)")[0])
                self.assertIn("두 번째 문서 MR에 라벨 deliverables가 있는지 보세요", out)
                self.assertIn(f"문서 MR에 마일스톤 {MILESTONE}가 걸렸는지 보세요", out)

    def test_f_pl_22_ac4_snapshot_versions_and_plan_link(self):
        no_link = ledger()
        with_link = ledger().replace("## 계획\n", "## 계획\n\n- 링크: 합성 문서\n", 1)
        legacy_code, legacy = gate(snapshot([no_link]))
        self.assertEqual(legacy_code, 0, legacy)
        self.assertEqual(legacy.count(LEGACY_NOTICE), 1, legacy)
        self.assertEqual(without_sha(legacy).replace(LEGACY_NOTICE + "\n", ""), BASE_PASS)
        for body in (no_link, with_link):
            code, out = gate(v2([body]))
            self.assertEqual(code, 0, out)
            self.assertEqual(without_sha(out), BASE_PASS)
        for key in ("snapshot_version", "mode", "doc_mrs", "short_path", "calls"):
            snap = v2()
            del snap[key]
            self.assertEqual(gate(snap)[0], 2, key)
        self.assertEqual(gate(v2() | {"mode": "short-path"})[0], 2)

    def test_f_pl_22_ac4_fetch_doc_mrs_once_and_preserve_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp)
            path = doc_mrs_path()
            raw = [item | {"description": "합성 본문", "work_in_progress": False} for item in DOC_MRS]
            result = world.fetch(data=responses() | {path: raw})
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            doc_calls = [call for call in world.calls() if "/merge_requests?" in call[-1]]
            self.assertEqual(doc_calls, [["api", "--hostname", "gitlab.example", path]])
            file, = world.snapshots()
            snap = json.loads(file.read_text(encoding="utf-8"))
            self.assertEqual((snap["snapshot_version"], snap["mode"], snap["short_path"]), (2, "ledger", None))
            self.assertEqual(snap["doc_mrs"], DOC_MRS)
            replay = world.run("--from-snapshot", str(file))
            self.assertEqual((replay.returncode, replay.stdout), (result.returncode, result.stdout))
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp)
            result = world.fetch(data=responses() | {doc_mrs_path(): {"__exit__": 1}})
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertEqual(world.snapshots(), [])
            full_page = DOC_MRS + [FIRST | {"iid": 100 + offset} for offset in range(100 - len(DOC_MRS))]
            result = world.fetch(data=responses() | {doc_mrs_path(): full_page})
            self.assertEqual(result.returncode, 2, result.stdout)
            self.assertEqual(result.stdout.count("문서 MR 목록이 100개여서 다음 페이지가 있을 수 있습니다"), 1)
            self.assertNotIn("(G14)", result.stdout)
            self.assertNotIn("(G15)", result.stdout)
            self.assertEqual(world.snapshots(), [])


class DiagnosticsTest(unittest.TestCase):
    def test_f_pl_22_ac5_config_missing_empty_and_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            world = FakeWorld(tmp, ledger_repo=False)
            toml = world.root / "project.toml"
            env = world.env | {"GIT_CONFIG_GLOBAL": os.devnull}
            result = run_check("draft_gate.py", world.work, "--mr", "x!1", "--out", str(world.out), env=env)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertEqual(result.stderr.count("과제 설정을 찾지 못함 (찾아본 경로:"), 1, result.stderr)
            self.assertIn(str(world.root / "docs" / "project.toml"), result.stderr)
            self.assertNotIn("ledger_repo", result.stdout + result.stderr)
            toml.write_text(toml.read_text(encoding="utf-8") + 'ledger_repo = ""\n', encoding="utf-8")
            empty = world.fetch()
            self.assertEqual(empty.returncode, 2, empty.stdout + empty.stderr)
            self.assertIn("`[git] ledger_repo`를 채우세요", empty.stdout)
            self.assertIn(f"(설정 파일: {toml})", empty.stdout)
            toml.write_text(toml.read_text(encoding="utf-8") + 'ledger_repo = "doc"\n', encoding="utf-8")
            invalid = world.fetch()
            self.assertEqual(invalid.returncode, 2, invalid.stdout + invalid.stderr)
            self.assertIn(f"과제 설정을 읽을 수 없음 ({toml}:", invalid.stderr)
            self.assertEqual(world.calls(), [])
            self.assertEqual(world.snapshots(), [])

    def test_f_pl_22_ac5_bundle_config_missing_from_workspace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"
            docs = workspace / "docs"
            docs.mkdir(parents=True)
            (docs / "project.toml").write_text("[git]\n", encoding="utf-8")
            env = os.environ | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
            out = root / "out"
            asset = root / "x.png"
            asset.write_bytes(b"\x89PNG\r\n\x1a\n")
            for option, source in (("--file", "x"), ("--asset", str(asset))):
                with self.subTest(option=option):
                    result = run_check("bundle.py", workspace, "--out", str(out), option, source, env=env)
                    self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                    self.assertEqual(result.stderr.count("과제 설정을 찾지 못함 (찾아본 경로:"), 1, result.stderr)
                    self.assertIn(str(root / "docs" / "project.toml"), result.stderr)
                    self.assertNotIn("찾아본 경로:", result.stdout)
                    self.assertFalse(out.exists())

    def test_f_pl_22_ac6_absorbed_issue_with_no_ac_table(self):
        for body in ("## 할 일\n\n합성", "## 완료 조건\n\n표 없음", ""):
            with self.subTest(body=body):
                code, out = gate(v2(issues={5: body}))
                self.assertEqual(code, 2, out)
                hint = "흡수한 issue면 Closes에서 빼고 merge 뒤 닫습니다 (2단계)"
                self.assertEqual(out.count(hint), 1, out)
                self.assertIn(f"issue {REPO}#5", diagnostic_lines(out, hint)[0])
