"""F-PL-26 project-start 수락 시험: 진단(AC20), 선택 범위·주소 경계(AC21), 복제(AC22), 보류와 재실행(AC23).

합성 과제는 project_start_fixture.py로 만든다(kind=start: workspace에는 docs만, 답 파일 [clone]에 api 주소).
AC24는 QA 시나리오(F-PL-26-project-start-qa.md)이고 같은 준비 도구를 쓴다.
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from start_support import HOOKS, PLUGIN, StartCase, captured, fixture  # noqa: E402

URL = fixture.URLS["api"]


def tree_digest(root: Path) -> dict[str, str]:
    """작업 공간의 모든 파일(.git 안 포함) 내용 지문. 진단 전후 비교용."""
    found = {}
    for folder, _, files in os.walk(root):
        for name in files:
            path = Path(folder) / name
            if path.is_file():
                found[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return found


class DiagnoseTests(StartCase):
    """AC20: 진단은 읽기만 하고(설정·파일·refs 동일, 외부 호출 0) 누락 원인과 조치를 보인다."""

    kind = "start"

    def diagnose(self, *args, answers=True):
        result = self.answers("--diagnose", *args) if answers else self.init("--diagnose", *args)
        return result

    def test_f_pl_26_ac20_diagnose_partial_is_read_only(self):
        before, wire = tree_digest(self.x), len(self.wire())
        result = self.diagnose()
        self.assertEqual(result.returncode, 3, result.stdout)
        self.assertIn(f"준비 필요 api: 폴더 누락, 복제 필요 → 주소를 확인하고 --clone api --clone-url {URL}", result.stdout)
        self.assertIn("호스트 qa.invalid, 경로 team/api", result.stdout)
        self.assertIn(f"위치 {(self.ws / 'api').as_posix()}", result.stdout)
        self.assertIn("원격 미확인 api", result.stdout)
        self.assertIn("안내: PM 주소 없음", result.stdout)
        self.assertEqual(tree_digest(self.x), before)
        self.assertEqual(len(self.wire()), wire)
        self.assertEqual(sorted(os.listdir(self.ws)), ["docs"])

    def test_f_pl_26_ac20_diagnose_empty_folder(self):
        empty = self.x / "empty"
        empty.mkdir()
        result = self.py("tools/init/init.py", "--workspace", empty, "--diagnose")
        self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
        self.assertIn("준비 필요", result.stdout)
        self.assertEqual(os.listdir(empty), [])

    def test_f_pl_26_ac20_diagnose_existing_project_ready(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        init = self.answers()
        self.assertEqual(init.returncode, 0, init.stdout)
        self.assertIn("api: 검증 명령 승인 필요", self.diagnose().stdout)
        self.git(self.api, "switch", "-q", "-c", "feature/12-demo")
        self.git(self.api, "commit", "-q", "--allow-empty", "-m", "[#12] feat: 첫")
        self.assertEqual(self.verify("--approve-command", "sh qa-verify.sh").returncode, 0)
        before, wire = tree_digest(self.x), len(self.wire())
        result = self.diagnose()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("로컬 준비: 됨 (원격은 미확인 — 전체 완료 아님)", result.stdout)
        self.assertEqual((tree_digest(self.x), len(self.wire())), (before, wire))

    def test_f_pl_26_ac20_diagnose_mode_and_config_errors(self):
        combos = [("--diagnose", "--check"), ("--diagnose", "--approve", "abc"), ("--diagnose", "--report", "r.txt"),
                  ("--diagnose", "--update-copy"), ("--diagnose", "--clone", "api", "--clone-url", URL),
                  ("--check", "--clone", "api", "--clone-url", URL), ("--clone-url", URL, "--diagnose")]
        for combo in combos:
            with self.subTest(combo):
                result = self.answers(*combo)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.set_config('verified_push_repos = ["api"]', 'verified_push_repos = "api"')
        result = self.diagnose()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("verified_push_repos", result.stdout)


class BoundaryTests(StartCase):
    """AC21: 복제 주소·대상 경계와 선택 저장소의 원격 준비 확인."""

    kind = "start"

    def write_answers(self, url: str, name="api"):
        (self.x / "answers.toml").write_text(f'docs = "docs"\nassignee = "demo"\n\n[clone]\n{name} = "{url}"\n',
                                             encoding="utf-8")

    def test_f_pl_26_ac21_boundaries_url_rejections(self):
        bad = {
            "불일치": (URL, "https://qa.invalid/team/api2.git"),
            "그룹 밖": ("https://qa.invalid/zz/api.git", None),
            "호스트 밖": ("https://zz.invalid/team/api.git", None),
            "HTTP": ("http://qa.invalid/team/api.git", None),
            "인증 정보": ("https://demo:synthetic-secret@qa.invalid/team/api.git", None),
            "상위 이동": ("https://qa.invalid/team/../zz/api.git", None),
            "인코딩": ("https://qa.invalid/team/%2e%2e/api.git", None),
            "질의": ("https://qa.invalid/team/api.git?x=1", None),
        }
        for label, (answer, given) in bad.items():
            with self.subTest(label):
                self.write_answers(answer)
                result = self.answers("--clone", "api", "--clone-url", given or answer)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertNotIn("synthetic-secret", result.stdout + result.stderr)
                self.assertFalse((self.ws / "api").exists())
        self.write_answers(URL)
        self.assertEqual(self.answers("--clone", "zz", "--clone-url", URL).returncode, 2)  # 등록 안 된 이름
        self.assertEqual(self.answers("--clone", "api").returncode, 2)  # 주소 누락
        self.assertFalse(any("upload-pack" in line for line in self.wire()))

    def test_f_pl_26_ac21_boundaries_diagnose_hides_invalid_clone_url(self):
        for answer in ("https://demo:synthetic-secret@qa.invalid/team/api.git",
                       "https://qa.invalid/team/api.git?synthetic-secret=1", "ssh://synthetic-secret@qa.invalid/team/api"):
            with self.subTest(answer):
                self.write_answers(answer)
                result = self.answers("--diagnose")
                self.assertEqual(result.returncode, 3, result.stdout + result.stderr)
                self.assertIn("준비 필요 api: 폴더 누락, 답 [clone] 주소 거절", result.stdout)
                self.assertNotIn("synthetic-secret", result.stdout + result.stderr)
                self.assertNotIn("--clone-url", result.stdout)

    def test_f_pl_26_ac21_boundaries_rewrite_and_link_rejected(self):
        self.write_answers(URL)
        self.git(self.x, "config", "--global", f"url.{(self.x / 'api.git').as_posix()}.insteadOf", URL)
        result = self.answers("--clone", "api", "--clone-url", URL)
        self.assertEqual(result.returncode, 2)
        self.assertIn("insteadOf", result.stdout)
        self.git(self.x, "config", "--global", "--remove-section", f"url.{(self.x / 'api.git').as_posix()}")
        target = self.x / "elsewhere"
        target.mkdir()
        try:
            (self.ws / "api").symlink_to(target, target_is_directory=True)
        except OSError:
            import _winapi
            _winapi.CreateJunction(str(target), str(self.ws / "api"))
        result = self.answers("--clone", "api", "--clone-url", URL)
        self.assertEqual(result.returncode, 2)
        self.assertIn("링크", result.stdout)

    def test_f_pl_26_ac21_boundaries_redirect_refused(self):
        self.mode("redirect")
        result = self.answers("--clone", "api", "--clone-url", URL)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("리다이렉트", result.stdout)
        self.assertFalse((self.ws / "api").exists())
        self.assertEqual([e for e in os.listdir(self.ws) if e.startswith(".")], [])

    def test_f_pl_26_ac21_boundaries_existing_other_target(self):
        (self.ws / "api").mkdir()
        (self.ws / "api/keep.txt").write_text("zz\n", encoding="utf-8")
        result = self.answers("--clone", "api", "--clone-url", URL)
        self.assertEqual(result.returncode, 3)
        self.assertEqual((self.ws / "api/keep.txt").read_text(encoding="utf-8"), "zz\n")
        shutil.rmtree(self.ws / "api")
        self.git(self.ws, "init", "-q", "api")
        self.git(self.ws / "api", "remote", "add", "origin", "https://qa.invalid/team/other.git")
        result = self.answers("--clone", "api", "--clone-url", URL)
        self.assertEqual(result.returncode, 3)
        self.assertIn("origin이 이 주소와 다름", result.stdout)

    def test_f_pl_26_ac21_boundaries_manual_install_offline(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        self.mode("offline")
        result = self.install()
        self.assertEqual(result.returncode, 1)
        self.assertIn("보류: api", result.stdout)
        check = self.init("--check")
        self.assertEqual(check.returncode, 3)

    def test_f_pl_26_ac21_boundaries_selected_needing_remote_write_held(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        state = json.loads((self.x / "host.json").read_text(encoding="utf-8"))
        state["protected"]["team/api"] = ["main"]  # dev 보호가 없어 원격 쓰기(보호 설정)가 필요
        (self.x / "host.json").write_text(json.dumps(state), encoding="utf-8")
        before = self.local_config(self.api)
        result = self.answers()
        self.assertIn("사람 몫 api: 보류 (원격 쓰기 필요", result.stdout)
        self.assertEqual(self.local_config(self.api), before)
        self.assertEqual(self.config_value(self.docs, "core.hooksPath"), HOOKS.as_posix())
        self.assertNotIn("POST", "\n".join(self.wire()))
        self.assertFalse(any("receive-pack" in line for line in self.wire()))
        # 사람이 원격을 준비한 뒤 다시 부르면 설치된다
        state["protected"]["team/api"] = ["main", "dev"]
        (self.x / "host.json").write_text(json.dumps(state), encoding="utf-8")
        again = self.answers()
        self.assertEqual(again.returncode, 0, again.stdout)
        self.assertEqual(self.config_value(self.api, "core.hooksPath"), HOOKS.as_posix())

    def test_f_pl_26_ac21_boundaries_approve_rerun_cannot_bypass(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        self.assertEqual(self.answers().returncode, 0)
        self.git(self.api, "remote", "set-head", "origin", "-d")  # 기본 ref 누락
        result = self.answers("--approve", "000000000000")
        self.assertIn("사람 몫 api: 보류", result.stdout)
        self.assertFalse(any("receive-pack" in line or "POST" in line for line in self.wire()))

    def snapshot(self):
        return self.local_config(self.api), len(self.wire())

    def assert_no_writes(self, before):
        config, wire = before
        self.assertEqual(self.local_config(self.api), config)
        added = self.wire()[wire:]
        self.assertFalse([line for line in added if "receive-pack" in line or "\tPOST" in line or "\tPUT" in line])

    def assert_held_only(self, reason: str):
        # 보류 사유가 이 하나뿐인지(다른 차단 사유에 가려지지 않았는지) install과 init 양쪽에서 본다.
        before = self.snapshot()
        install = self.install()
        self.assertEqual(install.returncode, 1, install.stdout)
        self.assertIn(f"보류: api ({reason})\n", install.stdout)
        self.assert_no_writes(before)
        self.assertIsNone(self.config_value(self.api, "core.hooksPath"))
        init = self.answers()
        self.assertIn(f"사람 몫 api: 보류 ({reason}) — ", init.stdout)
        self.assert_no_writes(before)
        self.assertIsNone(self.config_value(self.api, "core.hooksPath"))

    def assert_recovered(self):
        self.git(self.api, "remote", "set-head", "origin", "--auto")
        self.assertEqual(self.git(self.api, "symbolic-ref", "refs/remotes/origin/HEAD").stdout.strip(),
                         "refs/remotes/origin/dev")
        again = self.answers()
        self.assertEqual(again.returncode, 0, again.stdout)
        self.assertEqual(self.config_value(self.api, "core.hooksPath"), HOOKS.as_posix())
        self.assertEqual(self.init("--check").returncode, 0)

    def test_f_pl_26_ac21_boundaries_local_default_ref_mismatch_held_then_recovered(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        # 로컬 origin/HEAD만 다른 원격 추적 branch로 돌린다. 호스트 기본 branch는 dev 그대로.
        self.git(self.api, "update-ref", "refs/remotes/origin/main", "refs/remotes/origin/dev")
        self.git(self.api, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.assert_held_only("기본 ref 불일치 (로컬 origin/main, 원격 dev) — "
                              "git fetch origin; git remote set-head origin --auto 뒤 다시")
        self.assert_recovered()

    def test_f_pl_26_ac21_boundaries_missing_default_ref_held_then_recovered(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        self.git(self.api, "remote", "set-head", "origin", "-d")
        self.assert_held_only("기본 ref 없음 (git fetch origin; git remote set-head origin --auto)")
        self.assert_recovered()

    def test_f_pl_26_ac21_boundaries_host_default_changed_after_install(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        self.assertEqual(self.answers().returncode, 0)
        self.assertEqual(self.init("--check").returncode, 0)
        bare = ["git", "--git-dir", self.bare]
        self.run_cmd([*bare, "branch", "main", "dev"])
        self.run_cmd([*bare, "symbolic-ref", "HEAD", "refs/heads/main"])  # 호스트 기본 branch만 바뀜
        reason = "기본 ref 불일치 (로컬 origin/dev, 원격 main) — git fetch origin; git remote set-head origin --auto 뒤 다시"
        before = self.snapshot()
        check = self.init("--check")
        self.assertEqual(check.returncode, 3, check.stdout)
        self.assertIn(f"셋팅 안 됨 api: {reason}\n", check.stdout)
        self.assert_no_writes(before)
        install = self.install()
        self.assertEqual(install.returncode, 1, install.stdout)
        self.assertIn(f"보류: api ({reason})\n", install.stdout)
        self.assert_no_writes(before)
        # 호스트 기본 branch를 되돌리면 다시 셋팅 됨
        self.run_cmd([*bare, "symbolic-ref", "HEAD", "refs/heads/dev"])
        recovered = self.init("--check")
        self.assertEqual(recovered.returncode, 0, recovered.stdout)
        self.assertEqual(self.install().returncode, 0)

    def test_f_pl_26_ac21_boundaries_activation_notice_in_init_report(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        report = self.x / "init-report.txt"
        result = self.answers("--report", report)
        self.assertEqual(result.returncode, 0, result.stdout)
        notice = f"안내: api 검증·푸시는 등록 경로 {self.api.as_posix()}의 작업 트리에서만 (다른 위치의 worktree는 거절)"
        for text in (result.stdout, report.read_text(encoding="utf-8")):
            self.assertIn(notice, text)
            self.assertLess(text.index(notice), text.index("연결 api"))


class CloneTests(StartCase):
    """AC22: 승인 대상 하나 복제, 기존 일치 저장소 재사용, 실패·중단 1과 임시물 정리."""

    kind = "start"

    def clone(self):
        return self.answers("--clone", "api", "--clone-url", URL)

    def temporaries(self) -> list[str]:
        return [entry for entry in os.listdir(self.ws) if entry.startswith(".") and ".clone-" in entry]

    def test_f_pl_26_ac22_clone_once_then_reuse(self):
        result = self.clone()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn(f"복제 api: {self.api.as_posix()}", result.stdout)
        self.assertIn("다음: --diagnose로 다시 진단", result.stdout)
        self.assertEqual(self.git(self.api, "remote", "get-url", "origin").stdout.strip(), URL)
        self.assertEqual(self.git(self.api, "symbolic-ref", "refs/remotes/origin/HEAD").stdout.strip(),
                         "refs/remotes/origin/dev")
        self.assertEqual(self.temporaries(), [])
        self.assertIsNone(self.config_value(self.api, "core.hooksPath"))  # 자동 훅 설치 없음
        wire = len(self.wire())
        again = self.clone()
        self.assertEqual(again.returncode, 0)
        self.assertIn("재사용 api", again.stdout)
        self.assertEqual(len(self.wire()), wire)  # 재사용은 원격을 부르지 않는다

    def test_f_pl_26_ac22_clone_failures_then_retry(self):
        (self.ws / "docs/keep.txt").write_text("zz\n", encoding="utf-8")
        for mode in ("auth", "break", "offline"):
            with self.subTest(mode):
                self.mode(mode)
                result = self.clone()
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("실패 복제 api", result.stdout)
                self.assertFalse(self.api.exists())
                self.assertEqual(self.temporaries(), [])
        self.assertIn("원격 인증 실패", self.clone_with("auth").stdout)
        self.mode("online")
        self.assertEqual(self.clone().returncode, 0)
        self.assertEqual((self.ws / "docs/keep.txt").read_text(encoding="utf-8"), "zz\n")

    def clone_with(self, mode):
        self.mode(mode)
        return self.clone()

    def test_f_pl_26_ac22_clone_cleanup_failure_reported_and_diagnosed(self):
        argv = ["--workspace", str(self.ws), "--answers", str(self.x / "answers.toml"), "--clone", "api", "--clone-url", URL]
        with self.in_process("tools/init", "init", argv) as init:
            def interrupted(temporary, target, url, core):
                raise init.clone.CloneFailed("주입한 마무리 실패", temporary)  # 받은 뒤 이름 바꾸기 전에 멈춤

            with mock.patch.object(init.clone, "finish", interrupted), \
                    mock.patch.object(init.clone, "remove_tree", lambda path: False), captured() as out:
                code = init.main()
        self.assertEqual(code, 1)
        left = self.temporaries()
        self.assertEqual(len(left), 1, out.getvalue())
        self.assertIn(f"남은 임시 경로: {(self.ws / left[0]).as_posix()}", out.getvalue())
        result = self.answers("--diagnose")
        self.assertEqual(result.returncode, 3)
        self.assertIn("중단 잔여물", result.stdout)
        self.assertEqual(self.temporaries(), left)  # 자동으로 지우지 않는다

    def test_f_pl_26_ac22_clone_rename_failure_cleans_or_reports(self):
        argv = ["--workspace", str(self.ws), "--answers", str(self.x / "answers.toml"), "--clone", "api", "--clone-url", URL]
        for cleaned in (True, False):
            with self.subTest(cleaned=cleaned), self.in_process("tools/init", "init", argv) as init:
                locked = mock.patch.object(init.clone.os, "rename", side_effect=PermissionError("synthetic lock"))
                keep = mock.patch.object(init.clone, "remove_tree", lambda path: False)
                with locked, (contextlib.nullcontext() if cleaned else keep), captured() as out:
                    code = init.main()
                self.assertEqual(code, 1, out.getvalue())
                self.assertIn("실패 복제 api: 임시 폴더를 대상 이름으로 바꾸지 못함", out.getvalue())
                self.assertFalse(self.api.exists())
                left = self.temporaries()
                if cleaned:
                    self.assertEqual(left, [])
                else:
                    self.assertEqual(len(left), 1)
                    self.assertIn(f"남은 임시 경로: {(self.ws / left[0]).as_posix()}", out.getvalue())
                    fixture.remove_tree(self.ws / left[0])


class RepeatTests(StartCase):
    """AC23: 재실행 결과 동일, 승인 요청 0건, 충돌 저장소 불변, 등록한 플러그인의 훅 충돌."""

    kind = "start"

    def test_f_pl_26_ac23_repeat_candidates_then_stable(self):
        first = self.answers("--diagnose").stdout
        self.assertEqual(first.count("폴더 누락, 복제 필요"), 1)
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        self.assertEqual(self.answers("--diagnose").stdout.count("폴더 누락, 복제 필요"), 0)
        one = self.answers()
        self.assertEqual(one.returncode, 0, one.stdout)
        copies = tree_digest(self.docs / "work-method")
        wire = len(self.wire())
        two = self.answers()
        self.assertEqual(two.returncode, 0, two.stdout)
        self.assertNotIn("승인 값", two.stdout)
        self.assertFalse([line for line in two.stdout.splitlines() if line.startswith(("만듦 ", "갱신 ", "다름 "))])
        added = self.wire()[wire:]
        self.assertFalse([line for line in added if "receive-pack" in line or "\tPOST" in line or "\tPUT" in line])
        self.assertEqual(tree_digest(self.docs / "work-method"), copies)
        self.assertEqual(self.answers().stdout, two.stdout)

    def test_f_pl_26_ac23_repeat_conflicting_repo_untouched(self):
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        hook = self.api / ".git/hooks/pre-push"
        hook.write_text("#!/bin/sh\nexit 7\n", encoding="utf-8", newline="\n")
        (self.api / "AGENTS.md").unlink()
        self.git(self.api, "commit", "-q", "-am", "[#1] chore: 안내 파일 지움")  # 아직 하네스 설치 전
        before = (tree_digest(self.api), self.local_config(self.api))
        result = self.answers()
        self.assertIn("사람 몫 api: 보류 (기본 훅 pre-push", result.stdout)
        self.assertEqual((tree_digest(self.api), self.local_config(self.api)), before)
        self.assertEqual(self.init("--check").returncode, 3)
        self.assertIn("훅 충돌", self.init("--check").stdout)

    def test_f_pl_26_ac23_repeat_registered_plugin_conflict(self):
        copy = self.ws / "project"
        shutil.copytree(PLUGIN, copy, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"))
        self.git(copy, "init", "-q")
        self.git(copy, "add", ".")
        self.git(copy, "commit", "-q", "-m", "zz plugin copy")
        self.assertEqual(self.answers("--clone", "api", "--clone-url", URL).returncode, 0)
        self.set_config('repos = ["docs", "api"]', 'repos = ["docs", "api", "project"]')
        run = lambda *args: self.run_cmd([sys.executable, copy / "tools/init/init.py", "--workspace", self.ws, *args])  # noqa: E731
        first = run("--answers", self.x / "answers.toml")
        self.assertEqual(first.returncode, 0, first.stdout)
        self.assertNotIn("만듦 project/", first.stdout)  # 플러그인에는 안내 파일을 깔지 않는다
        check = run("--check")
        self.assertEqual(check.returncode, 0, check.stdout)
        (copy / ".git/hooks/pre-push").write_text("#!/bin/sh\nexit 7\n", encoding="utf-8", newline="\n")
        conflicted = run("--check")
        self.assertEqual(conflicted.returncode, 3, conflicted.stdout)
        self.assertIn("셋팅 안 됨 project: 훅 충돌", conflicted.stdout)


class FixtureTests(unittest.TestCase):
    """AC24 준비: start 준비 도구의 상태(docs만 복제, 답 파일 [clone], 빈 [plan])."""

    def test_f_pl_26_ac24_fixture_start_state(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            x = Path(tmp) / "f26"
            fixture.build(x, "start")
            env = fixture.process_env(x)
            self.assertEqual(fixture.isolation_problems(x, env) + fixture.transport_problems(x, env), [])
            self.assertEqual(sorted(os.listdir(x / "workspace")), ["docs"])
            answers = (x / "answers.toml").read_text(encoding="utf-8")
            self.assertIn(f'api = "{URL}"', answers)
            import tomllib

            config = tomllib.loads((x / "workspace/docs/project.toml").read_text(encoding="utf-8"))
            self.assertEqual((config["git"]["verified_push_repos"], config["verify"]["api"], "pm_url" in config["plan"]),
                             (["api"], "sh qa-verify.sh", False))


if __name__ == "__main__":
    unittest.main()
