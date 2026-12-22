"""F-PL-24 project-start 수락 시험: 기존 훅 보류(AC19), 선택·메시지(AC20), 계획(AC21), 실행 증거(AC22), ref 경계(AC23).

합성 과제는 project_start_fixture.py로 만든다(HTTPS 전송·glab 대역, HOME·USERPROFILE·Git 설정 격리).
AC24는 QA 시나리오(F-PL-24-project-start-qa.md)이고, 같은 준비 도구의 격리 점검을 여기서도 확인한다.
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from start_support import BRANCH, HOOKS, PLUGIN, REF, ZERO, StartCase, captured, fixture  # noqa: E402

OLD_HOOK = "#!/bin/sh\necho QA-OLD-HOOK >&2\nexit 7\n"


def hook_file(folder: Path, name="pre-push", body=OLD_HOOK) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_text(body, encoding="utf-8", newline="\n")
    path.chmod(0o755)
    return path


class HookHoldTests(StartCase):
    """AC19: 기존 훅과 다른 설정은 보류하고 원래 차단을 유지한다. 보류 저장소에는 아무것도 쓰지 않는다."""

    def test_f_pl_24_ac19_hooks_default_hook_held_and_still_runs(self):
        hook_file(self.api / ".git/hooks")
        before = self.local_config(self.api)
        result = self.install()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("보류: api (기본 훅 pre-push (.git/hooks))", result.stdout)
        self.assertIn("복구 순서", result.stdout)
        self.assertIn(f"연결: docs -> {HOOKS.as_posix()}", result.stdout)  # 다른 저장소의 설치 성공과 구별
        self.assertEqual(self.local_config(self.api), before)
        self.work()
        pushed = self.push()
        self.assertNotEqual(pushed.returncode, 0)
        self.assertIn("QA-OLD-HOOK", pushed.stderr)
        self.assertIsNone(self.remote_sha())

    def test_f_pl_24_ac19_hooks_samples_are_not_conflicts(self):
        hook_file(self.api / ".git/hooks", "pre-push.sample")
        self.installed()
        self.assertEqual(self.config_value(self.api, "core.hooksPath"), HOOKS.as_posix())

    def test_f_pl_24_ac19_hooks_explicit_empty_and_global_paths_held(self):
        other = self.x / "other-hooks"
        hook_file(other)
        cases = {
            "명시": lambda: self.git(self.api, "config", "core.hooksPath", other.as_posix()),
            "빈": lambda: self.git(self.api, "config", "core.hooksPath", ""),
            "전역": lambda: self.git(self.api, "config", "--global", "core.hooksPath", other.as_posix()),
        }
        for label, arrange in cases.items():
            with self.subTest(label):
                self.git(self.api, "config", "--local", "--unset-all", "core.hooksPath", check=False)
                self.git(self.api, "config", "--global", "--unset-all", "core.hooksPath", check=False)
                arrange()
                before = self.local_config(self.api)
                result = self.install()
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("보류: api", result.stdout)
                self.assertEqual(self.local_config(self.api), before)
        self.git(self.api, "config", "--global", "--unset-all", "core.hooksPath", check=False)

    def test_f_pl_24_ac19_hooks_other_project_config_held(self):
        self.git(self.api, "config", "project.config", (self.x / "other/project.toml").as_posix())
        result = self.install()
        self.assertEqual(result.returncode, 1)
        self.assertIn("보류: api", result.stdout)
        self.assertIsNone(self.config_value(self.api, "core.hooksPath"))

    def test_f_pl_24_ac19_hooks_legacy_saved_path_remove_then_manual_fix(self):
        # 구판: 이 플러그인 훅 + 다른 경로 보관. 재설치 보류, --check 3, --remove 뒤에도 충돌이면 3, 수동 조정 뒤 0.
        other = self.x / "legacy-hooks"
        hook_file(other)
        self.git(self.api, "config", "core.hooksPath", HOOKS.as_posix())
        self.git(self.api, "config", "project.previousHooksPath", json.dumps(other.as_posix()))
        self.git(self.api, "config", "project.config", self.config.as_posix())
        result = self.install()
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("보류: api", result.stdout)
        check = self.init("--check")
        self.assertEqual(check.returncode, 3, check.stdout)
        self.assertIn("api", check.stdout)
        removed = self.install("--remove", "--only", "api")
        self.assertEqual(removed.returncode, 0, removed.stdout)
        self.assertEqual(self.config_value(self.api, "core.hooksPath"), other.as_posix())  # 원래 값 복원
        self.assertIsNone(self.config_value(self.api, "project.previousHooksPath"))
        self.assertEqual(self.init("--check").returncode, 3)  # 충돌이 남음
        self.assertEqual(self.install().returncode, 1)
        self.git(self.api, "config", "--unset-all", "core.hooksPath")  # 관리자가 기존 훅을 정리
        self.installed()
        self.assertEqual(self.init("--check").returncode, 0, self.init("--check").stdout)

    def test_f_pl_24_ac19_hooks_unselected_legacy_conflict_itself_gives_check_3(self):
        # 미선택(docs) 구판 충돌: --check 3의 원인이 훅 충돌 줄 그 자체인지, 충돌 판정을 끄면 0이 되는지 본다.
        self.installed()
        self.assertEqual(self.init("--check").returncode, 0)
        other = self.x / "legacy-docs-hooks"
        hook_file(other)
        self.git(self.docs, "config", "project.previousHooksPath", json.dumps(other.as_posix()))
        conflict = "셋팅 안 됨 docs: 훅 충돌"
        check = self.init("--check")
        self.assertEqual(check.returncode, 3, check.stdout)
        lines = [line for line in check.stdout.splitlines() if line.startswith("셋팅 안 됨")]
        self.assertTrue(lines and all(line.startswith(conflict) for line in lines), check.stdout)  # 원인은 충돌뿐
        argv = ["--workspace", str(self.ws), "--check"]
        with self.in_process("tools/init", "init", argv) as init:
            with mock.patch.object(init.guard.hook_guard, "conflicts", lambda *_: []), captured() as out:
                self.assertEqual(init.main(), 0, out.getvalue())  # 충돌 판정만 빼면 3이 사라짐
        self.assertEqual(self.install().returncode, 1)
        removed = self.install("--remove", "--only", "docs")
        self.assertEqual(removed.returncode, 0, removed.stdout)
        self.assertEqual(self.config_value(self.docs, "core.hooksPath"), other.as_posix())
        check = self.init("--check")
        self.assertEqual(check.returncode, 3, check.stdout)
        self.assertIn(conflict, check.stdout)  # --remove 뒤에도 충돌이 남음
        self.git(self.docs, "config", "--unset-all", "core.hooksPath")  # 관리자가 기존 훅을 정리
        self.installed()
        self.assertEqual(self.config_value(self.docs, "project.verifiedPush"), "off")
        self.assertEqual(self.init("--check").returncode, 0)

    def test_f_pl_24_ac19_hooks_unselected_legacy_without_conflict_reinstalls(self):
        self.git(self.docs, "config", "core.hooksPath", HOOKS.as_posix())
        self.git(self.docs, "config", "project.previousHooksPath", "null")
        self.git(self.docs, "config", "project.config", self.config.as_posix())
        self.installed()
        self.assertEqual(self.config_value(self.docs, "project.verifiedPush"), "off")

    def test_f_pl_24_ac19_hooks_install_repeat_remove_keeps_values(self):
        self.git(self.docs, "config", "zz.keep", "1")
        self.installed()
        first = self.local_config(self.docs)
        self.installed()
        self.assertEqual(self.local_config(self.docs), first)
        self.assertEqual(self.install("--remove").returncode, 0)
        after = self.local_config(self.docs)
        self.assertIn("zz.keep=1", after)
        for key in ("core.hookspath", "project.config", "project.previoushookspath", "project.verifiedpush"):
            self.assertNotIn(key, after.lower())

    def test_f_pl_24_ac19_hooks_remove_refuses_foreign_owner(self):
        self.installed()
        self.git(self.docs, "config", "core.hooksPath", (self.x / "someone").as_posix())
        result = self.install("--remove", "--only", "docs")
        self.assertEqual(result.returncode, 1)
        self.assertIn("소유자가 이 플러그인이 아님", result.stdout)
        self.assertEqual(self.config_value(self.docs, "core.hooksPath"), (self.x / "someone").as_posix())

    def failing_install(self, fail_on: set[tuple[str, str]]):
        with self.in_process("harness", "install", [str(self.config), "--only", "docs"]) as install:
            real = install.git_config

            def fake(repo, *args, missing=0):
                # 읽기: ("--null", …, "--get", 키). 쓰기: (키, 값). 지우기: ("--unset-all", 키).
                operation = None if args[0] == "--null" else (
                    ("unset", args[1]) if args[0] == "--unset-all" else ("set", args[0]))
                if operation in fail_on:
                    raise subprocess.CalledProcessError(4, ["git", "config"])
                return real(repo, *args, missing=missing)

            with mock.patch.object(install, "git_config", fake), captured() as out:
                code = install.main()
        return code, out.getvalue()

    def test_f_pl_24_ac19_hooks_midway_failure_rolls_back(self):
        before = self.local_config(self.docs)
        code, out = self.failing_install({("set", "project.config")})
        self.assertEqual(code, 1)
        self.assertIn("실패: docs (git config exit 4); 이번에 바꾼 설정은 되돌림", out)
        self.assertEqual(self.local_config(self.docs), before)

    def test_f_pl_24_ac19_hooks_restore_failure_reports_manual_steps(self):
        # project.config 쓰기 실패 → 이미 쓴 core.hooksPath를 지우려다 그것도 실패
        code, out = self.failing_install({("set", "project.config"), ("unset", "core.hooksPath")})
        self.assertEqual(code, 1)
        self.assertIn("되돌림 실패: core.hooksPath", out)
        self.assertIn("수동 복구: git -C", out)
        self.assertIn("--unset-all core.hooksPath", out)

    def test_f_pl_24_ac19_hooks_c1_instruction_kept(self):
        skill = (PLUGIN / "skills/init/SKILL.md").read_text(encoding="utf-8")
        for marker in ("S1", "S5"):
            self.assertIn(f"(표지 `{marker}`)", skill)


class SelectionTests(StartCase):
    """AC20: 선택 키·준비 조건과 commit-msg 번호 규칙."""

    def commit(self, repo, message, check=False):
        return self.git(repo, "commit", "--allow-empty", "-m", message, check=check)

    def test_f_pl_24_ac20_issue_key_errors_block_install(self):
        cases = {"타입": 'verified_push_repos = "api"', "중복": 'verified_push_repos = ["api", "api"]',
                 "미등록": 'verified_push_repos = ["zz"]'}
        original = self.config.read_text(encoding="utf-8")
        for label, line in cases.items():
            with self.subTest(label):
                self.config.write_text(original.replace('verified_push_repos = ["api"]', line), encoding="utf-8")
                result = self.install()
                self.assertEqual(result.returncode, 1)
                self.assertIn("설정 오류", result.stdout)
                self.assertIn("아무 저장소도 바꾸지 않음", result.stdout)
                self.assertIsNone(self.config_value(self.docs, "core.hooksPath"))

    def test_f_pl_24_ac20_issue_custom_pattern_and_ssh_origin_held(self):
        cases = {
            "패턴": lambda: self.set_config("feat|fix|docs|chore|refactor|test)", "feat|fix)"),
            "SSH": lambda: self.git(self.api, "remote", "set-url", "origin", "ssh://git@qa.invalid/team/api.git"),
        }
        for label, arrange in cases.items():
            with self.subTest(label):
                arrange()
                result = self.install()
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("보류: api", result.stdout)
                self.assertIsNone(self.config_value(self.api, "project.verifiedPush"))
                self.setUp()

    def test_f_pl_24_ac20_issue_offline_host_holds_selected(self):
        self.mode("offline")
        result = self.install()
        self.assertEqual(result.returncode, 1)
        self.assertIn("호스트에서 기본 branch를 확인하지 못함", result.stdout)
        self.assertIsNone(self.config_value(self.api, "core.hooksPath"))

    def test_f_pl_24_ac20_issue_commit_numbers(self):
        self.installed()
        self.git(self.api, "switch", "-q", "-c", BRANCH)
        self.assertEqual(self.commit(self.api, "[#12] feat: 맞는 번호").returncode, 0)
        for message in ("[#77] feat: 다른 번호", "Merge branch 'zz'", "Revert \"zz\"", "feat: 번호 없음"):
            with self.subTest(message):
                result = self.commit(self.api, message)
                self.assertNotEqual(result.returncode, 0, message)
                self.assertIn("선택 저장소 api", result.stderr)
        self.git(self.api, "switch", "-q", "--detach")
        detached = self.commit(self.api, "[#12] feat: detached")
        self.assertNotEqual(detached.returncode, 0)
        self.assertIn("HEAD 없음 또는 detached", detached.stderr)
        self.git(self.api, "switch", "-q", "--orphan", "feature/14-demo")  # HEAD 없음(unborn)
        unborn = self.commit(self.api, "[#14] feat: x")
        self.assertNotEqual(unborn.returncode, 0)
        self.assertIn("HEAD 없음 또는 detached", unborn.stderr)
        self.assertNotEqual(self.git(self.api, "rev-parse", "-q", "--verify", "HEAD", check=False).returncode, 0)
        # 미선택 저장소는 종전 규칙 그대로(번호 대조 없음, Merge 문자열 예외 유지)
        self.git(self.docs, "switch", "-q", "-c", BRANCH)
        self.assertEqual(self.commit(self.docs, "[#77] docs: 종전 규칙").returncode, 0)
        self.assertEqual(self.commit(self.docs, "Merge branch 'zz'").returncode, 0)

    def test_f_pl_24_ac20_issue_real_merge_keeps_exception(self):
        self.installed()
        self.work()
        self.git(self.api, "switch", "-q", "-c", "feature/13-demo", "dev")
        self.git(self.api, "commit", "-q", "--allow-empty", "-m", "[#13] feat: 옆 작업")
        self.git(self.api, "switch", "-q", BRANCH)
        merged = self.git(self.api, "merge", "--no-ff", "--no-edit", "feature/13-demo", check=False)
        self.assertEqual(merged.returncode, 0, merged.stderr)

    def test_f_pl_24_ac20_issue_marker_missing_or_off_passes(self):
        self.installed()
        self.git(self.docs, "switch", "-q", "-c", "feature/3-demo")
        self.git(self.docs, "commit", "-q", "--allow-empty", "-m", "[#3] docs: 종전")
        line = f"HEAD {self.head(self.docs)} refs/heads/feature/3-demo {ZERO}\n"
        self.assertEqual(self.pre_push(line, url=fixture.URLS["docs"], repo=self.docs).returncode, 0)
        self.assertEqual(self.config_value(self.docs, "project.verifiedPush"), "off")
        self.config.rename(self.x / "moved.toml")  # 명시 미선택(off) + 설정 누락
        off_missing = self.pre_push(line, url=fixture.URLS["docs"], repo=self.docs)
        self.assertEqual(off_missing.returncode, 0, off_missing.stderr)
        self.git(self.docs, "config", "--unset", "project.verifiedPush")  # 구판 표시 없음 + 설정 누락
        self.assertEqual(self.pre_push(line, url=fixture.URLS["docs"], repo=self.docs).returncode, 0)

    def test_f_pl_24_ac20_issue_bad_key_blocks_unselected_push(self):
        self.installed()
        self.git(self.docs, "switch", "-q", "-c", "feature/3-demo")
        self.git(self.docs, "commit", "-q", "--allow-empty", "-m", "[#3] docs: 종전")
        self.set_config('verified_push_repos = ["api"]', 'verified_push_repos = "api"')
        line = f"HEAD {self.head(self.docs)} refs/heads/feature/3-demo {ZERO}\n"
        result = self.pre_push(line, url=fixture.URLS["docs"], repo=self.docs)
        self.assertEqual(result.returncode, 1)
        self.assertIn("verified_push_repos 타입", result.stderr)

    def test_f_pl_24_ac20_issue_newly_selected_before_reinstall_refused(self):
        self.installed()
        self.git(self.docs, "switch", "-q", "-c", "feature/3-demo")
        self.git(self.docs, "commit", "-q", "--allow-empty", "-m", "[#3] docs: 종전")
        self.set_config('verified_push_repos = ["api"]', 'verified_push_repos = ["api", "docs"]')
        line = f"HEAD {self.head(self.docs)} refs/heads/feature/3-demo {ZERO}\n"
        result = self.pre_push(line, url=fixture.URLS["docs"], repo=self.docs)
        self.assertEqual(result.returncode, 1)
        self.assertIn("새로 선택된 저장소", result.stderr)

    def test_f_pl_24_ac20_issue_active_state_problems_refused(self):
        sha = self.approved()
        line = f"HEAD {sha} {REF} {ZERO}\n"
        self.assertEqual(self.pre_push(line).returncode, 0)
        cases = {
            "선택 해제": (lambda: self.set_config('verified_push_repos = ["api"]', "verified_push_repos = []"),
                       "선택 해제됨"),
            "설정 누락": (lambda: self.config.rename(self.x / "gone.toml"), "과제 설정을 읽을 수 없음"),
            "기준 불일치": (lambda: self.git(self.api, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/zz"),
                       "기준 불일치"),
            "SSH로 바꿈": (lambda: self.git(self.api, "remote", "set-url", "origin", "ssh://git@qa.invalid/team/api.git"),
                       "origin이 설치 때와 다름"),
        }
        for label, (arrange, reason) in cases.items():
            with self.subTest(label):
                self.setUp()
                sha = self.approved()
                arrange()
                result = self.pre_push(f"HEAD {sha} {REF} {ZERO}\n")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(reason, result.stderr)
                self.assertIn("[harness] 푸시 거절: api #12", result.stderr)


class PlanTests(StartCase):
    """AC21: 계획 작업 블록. 이 저장소·이 번호의 블록 하나, 목표·검증 실제 값, 등록 저장소 안의 일반 파일."""

    def write_plan(self, text: str, path: Path | None = None) -> Path:
        path = path or self.plan
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def test_f_pl_24_ac21_plan_rejections(self):
        url = "https://qa.invalid/team/api/-/issues/12"
        bad = {
            "다른 번호": "https://qa.invalid/team/api/-/issues/77\n목표: 실제\n검증: 실제\n",
            "다른 저장소": "https://qa.invalid/team/docs/-/issues/12\n목표: 실제\n검증: 실제\n",
            "빈 값": f"{url}\n목표:\n검증: 실제\n",
            "TODO": f"{url}\n목표: TODO\n검증: 실제\n",
            "TBD": f"{url}\n목표: 실제\n검증: TBD\n",
            "자리표시자": f"{url}\n목표: <목표>\n검증: 실제\n",
            "URL뿐": f"{url}\n목표: https://qa.invalid/x\n검증: 실제\n",
            "중복": f"{url}\n목표: 실제\n검증: 실제\n\n{url}\n목표: 실제\n검증: 실제\n",
            "검증 누락": f"{url}\n목표: 실제\n",
        }
        sha = self.approved()
        self.assertEqual(len(self.verify_log()), 1)
        for label, text in bad.items():
            with self.subTest(label):
                self.write_plan(text)
                result = self.verify()
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("계획", result.stdout)
        self.assertEqual(len(self.verify_log()), 1)  # 명령은 한 번도 더 돌지 않았다
        self.write_plan(f"{url}\n목표: 고친 목표\n검증: 고친 검증\n")
        self.assertEqual(self.verify().returncode, 0)
        self.assertEqual(self.verify_log()[-1].split()[1:], [sha, "0"])

    def test_f_pl_24_ac21_plan_location_rules(self):
        self.approved()
        outside = self.x / "outside.md"
        outside.write_text(fixture.PLAN, encoding="utf-8")
        result = self.verify(plan=outside)
        self.assertEqual(result.returncode, 1)
        self.assertIn("계획이 과제 작업 공간 밖", result.stdout)
        protected = self.write_plan(fixture.PLAN, self.docs / "plans/first.csv")
        result = self.verify(plan=protected)
        self.assertEqual(result.returncode, 1)
        self.assertIn("보호 데이터", result.stdout)
        target = self.docs / "real-plans"
        target.mkdir()
        (target / "first.md").write_text(fixture.PLAN, encoding="utf-8")
        link = self.docs / "linked"
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError:
            import _winapi
            _winapi.CreateJunction(str(target), str(link))
        result = self.verify(plan=link / "first.md")
        self.assertEqual(result.returncode, 1)
        self.assertIn("링크", result.stdout)

    def test_f_pl_24_ac21_plan_github_and_gitlab_issue_urls(self):
        sys.path.insert(0, str(PLUGIN / "harness/checks"))
        import push_policy

        for origin, expected in (("https://github.com/team/api.git", "https://github.com/team/api/issues/12"),
                                 ("https://qa.invalid/team/api.git", "https://qa.invalid/team/api/-/issues/12")):
            with self.subTest(origin):
                ctx = push_policy.Active(self.api, "api", {}, self.config, origin, "refs/remotes/origin/dev")
                self.assertEqual(ctx.issue_url(12), expected)
                push_policy.plan_block(f"{expected}\n목표: 실제\n검증: 실제\n".encode(), expected)
                with self.assertRaises(push_policy.PolicyError):
                    push_policy.plan_block(f"{expected}\n목표: 실제\n검증: 실제\n".encode(), ctx.issue_url(77))


class EvidenceTests(StartCase):
    """AC22: 승인·실행·결과 기록. 승인 없으면 2와 로그 증가 0, 실패·중단은 이전 합격을 지운다."""

    def test_f_pl_24_ac22_result_approval(self):
        self.installed()
        sha = self.work()
        first = self.verify()
        self.assertEqual(first.returncode, 2)
        self.assertIn("검증 명령 승인 필요", first.stdout)
        wrong = self.verify("--approve-command", "sh other.sh")
        self.assertEqual(wrong.returncode, 2)
        self.assertEqual(self.verify_log(), [])
        self.assertEqual(self.verify("--approve-command", "sh qa-verify.sh").returncode, 0)
        self.assertEqual(self.verify_log()[-1].split()[1:], [sha, "0"])
        self.set_config('api = "sh qa-verify.sh"', 'api = "sh qa-verify.sh --zz"')  # 명령 변경 = 재승인
        self.assertEqual(self.verify().returncode, 2)
        self.assertEqual(len(self.verify_log()), 1)

    def test_f_pl_24_ac22_result_failure_invalidates_and_records_no_secrets(self):
        self.installed()
        script = self.api / "qa-verify.sh"
        script.write_text(script.read_text(encoding="utf-8").replace(
            "exit \"$code\"", "echo QA-OUTPUT token=synthetic-secret\nexit \"$code\""), encoding="utf-8", newline="\n")
        self.git(self.api, "switch", "-q", "-c", BRANCH)
        self.git(self.api, "commit", "-q", "-am", "[#12] test: 출력 표지")
        sha = self.head()
        passed = self.verify("--approve-command", "sh qa-verify.sh")
        self.assertEqual(passed.returncode, 0, passed.stdout)
        line = f"HEAD {sha} {REF} {ZERO}\n"
        self.assertEqual(self.pre_push(line).returncode, 0)
        (self.x / "verify-exit").write_text("7\n", encoding="utf-8")
        failed = self.verify()
        self.assertEqual(failed.returncode, 1)
        self.assertIn("검증 명령 exit 7", failed.stdout)
        refused = self.pre_push(line)
        self.assertEqual(refused.returncode, 1)
        self.assertIn("검증 기록 없음", refused.stderr)
        state = Path(self.git(self.api, "rev-parse", "--absolute-git-dir").stdout.strip()) / "project-verify"
        for path in state.iterdir():
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("QA-OUTPUT", text)
            self.assertNotIn("synthetic-secret", text)

    def test_f_pl_24_ac22_result_changes_after_success_refused(self):
        changes = {
            "계획 다른 블록": (lambda: self.plan.write_text(fixture.PLAN + "\nhttps://qa.invalid/team/api/-/issues/13\n"
                                                    "목표: 다른\n검증: 다른\n", encoding="utf-8"), "계획 내용"),
            "작업 트리": (lambda: (self.api / "zz.txt").write_text("zz\n", encoding="utf-8"), "작업 트리에 변경"),
            "새 커밋": (lambda: self.git(self.api, "commit", "-q", "--allow-empty", "-m", "[#12] test: 둘째"), "대상 SHA"),
        }
        for label, (arrange, reason) in changes.items():
            with self.subTest(label):
                self.setUp()
                self.approved()
                arrange()
                result = self.pre_push(f"HEAD {self.head()} {REF} {ZERO}\n")
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(reason, result.stderr)

    def test_f_pl_24_ac22_result_other_worktree_refused(self):
        installed = self.installed()
        self.assertIn(f"안내: api 검증·푸시는 등록 경로 {self.api.as_posix()}의 작업 트리에서만", installed.stdout)
        self.assertLess(installed.stdout.index("안내: api"), installed.stdout.index("연결: api"))  # 활성화 전 표시
        self.assertNotIn("안내: docs", installed.stdout)
        self.approved()
        other = self.x / "api-wt"
        self.git(self.api, "worktree", "add", "-q", "-b", "feature/14-demo", str(other))
        result = self.verify(cwd=other)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("등록 경로 밖", result.stdout + result.stderr)

    def test_f_pl_24_ac22_result_concurrent_second_run_refused(self):
        self.approved()
        slow = "sleep 3; " + (self.api / "qa-verify.sh").read_text(encoding="utf-8").split("\n", 1)[1]
        (self.api / "qa-verify.sh").write_text("#!/bin/sh\n" + slow, encoding="utf-8", newline="\n")
        self.git(self.api, "commit", "-q", "-am", "[#12] test: 느린 검증")
        self.assertEqual(self.verify("--approve-command", "sh qa-verify.sh").returncode, 0)
        results = {}
        first = threading.Thread(target=lambda: results.setdefault("first", self.verify()))
        first.start()
        time.sleep(1.5)
        results["second"] = self.verify()
        pushed = self.pre_push(f"HEAD {self.head()} {REF} {ZERO}\n")
        first.join(60)
        self.assertEqual(results["second"].returncode, 1)
        self.assertIn("다른 검증이 실행 중", results["second"].stdout)
        self.assertEqual(pushed.returncode, 1)
        self.assertIn("검증이 실행 중", pushed.stderr)
        self.assertEqual(results["first"].returncode, 0, results["first"].stdout)
        self.assertEqual(self.pre_push(f"HEAD {self.head()} {REF} {ZERO}\n").returncode, 0)

    def test_f_pl_24_ac22_result_stale_lock_recovers_after_reverify(self):
        sha = self.approved()
        state = Path(self.git(self.api, "rev-parse", "--absolute-git-dir").stdout.strip()) / "project-verify"
        dead = subprocess.Popen([sys.executable, "-c", "pass"])
        dead.wait()
        (state / "lock").write_text(json.dumps({"pid": dead.pid}), encoding="utf-8")
        (state / "result.json").unlink()  # 중단된 실행은 결과를 지운 뒤였다
        refused = self.pre_push(f"HEAD {sha} {REF} {ZERO}\n")
        self.assertEqual(refused.returncode, 1)
        self.assertIn("중단된 채 남음", refused.stderr)
        self.assertEqual(self.verify().returncode, 0)
        self.assertFalse((state / "lock").exists())
        self.assertEqual(self.pre_push(f"HEAD {sha} {REF} {ZERO}\n").returncode, 0)

    def test_f_pl_24_ac22_result_unreadable_lock_kept_with_manual_recovery(self):
        sha = self.approved()
        state = Path(self.git(self.api, "rev-parse", "--absolute-git-dir").stdout.strip()) / "project-verify"
        lock = state / "lock"
        lock.write_text("", encoding="utf-8")  # 실행권을 얻은 직후 기록 전에 중단된 경우
        for result in (self.pre_push(f"HEAD {sha} {REF} {ZERO}\n"), self.verify()):
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn(f"{lock.as_posix()}를 확인해 지운 뒤 다시 검증", result.stdout + result.stderr)
            self.assertTrue(lock.exists())  # 자동으로 지우지 않는다
        lock.unlink()  # 사람이 확인하고 지움
        self.assertEqual(self.verify().returncode, 0)
        self.assertEqual(self.pre_push(f"HEAD {sha} {REF} {ZERO}\n").returncode, 0)


class RefTests(StartCase):
    """AC23: 푸시 대상 경계. 실제 Git 푸시와 훅 직접 호출(전송 없이 금지 사례)을 함께 본다."""

    def test_f_pl_24_ac23_refs_real_push_with_command_credential_helper(self):
        sha = self.approved()
        helper = "credential.helper=!f() { echo username=demo; echo password=synthetic; }; f"
        pushed = self.push(f"HEAD:{REF}", "-c", "credential.helper=", "-c", helper)
        self.assertEqual(pushed.returncode, 0, pushed.stderr)
        self.assertEqual(self.remote_sha(), sha)
        second = self.work("[#12] test: 후속")
        self.assertEqual(self.push().returncode, 1)  # 재검증 전
        self.assertEqual(self.verify().returncode, 0)
        self.assertEqual(self.push().returncode, 0)  # fast-forward
        self.assertEqual(self.remote_sha(), second)
        self.assertNotIn("synthetic", "\n".join(self.wire()))

    def test_f_pl_24_ac23_refs_forbidden_targets(self):
        sha = self.approved()
        other = self.git(self.api, "rev-parse", "dev").stdout.strip()
        cases = {
            "다른 원격 이름": (f"HEAD {sha} {REF} {ZERO}\n", "upstream", fixture.URLS["api"], "origin이 아닌"),
            "인증 주소": (f"HEAD {sha} {REF} {ZERO}\n", "origin", "https://demo:x@qa.invalid/team/api.git", "주소"),
            "여러 ref": (f"HEAD {sha} {REF} {ZERO}\nHEAD {sha} refs/heads/feature/12-zz {ZERO}\n", "origin",
                       fixture.URLS["api"], "여러 ref"),
            "삭제": (f"(delete) {ZERO} {REF} {sha}\n", "origin", fixture.URLS["api"], "삭제"),
            "다른 이름": (f"HEAD {sha} refs/heads/feature/13-demo {ZERO}\n", "origin", fixture.URLS["api"], "같은 이름"),
            "태그": (f"refs/tags/v1 {sha} refs/tags/v1 {ZERO}\n", "origin", fixture.URLS["api"], "같은 이름"),
            "HEAD 아닌 커밋": (f"refs/heads/{BRANCH} {other} {REF} {ZERO}\n", "origin", fixture.URLS["api"], "HEAD가 아닌"),
            "비선형": (f"HEAD {sha} {REF} {'1' * 40}\n", "origin", fixture.URLS["api"], "조상이 아님"),
            "형식": (f"HEAD {sha} {REF}\n", "origin", fixture.URLS["api"], "해석할 수 없는"),
        }
        for label, (line, remote, url, reason) in cases.items():
            with self.subTest(label):
                result = self.pre_push(line, remote, url)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertIn(reason, result.stderr)
                self.assertNotIn("demo:x", result.stderr)
        self.assertEqual(self.pre_push("").returncode, 0)  # 빈 입력(보낼 것 없음)
        self.assertEqual(self.pre_push(f"HEAD {sha} {REF} {ZERO}\n").returncode, 0)
        self.assertEqual(self.pre_push(f"refs/heads/{BRANCH} {sha} {REF} {ZERO}\n").returncode, 0)

    def test_f_pl_24_ac23_refs_protected_and_unnumbered_branches(self):
        self.approved()
        for branch in ("dev", "main", "feature/zz-demo"):
            with self.subTest(branch):
                self.git(self.api, "switch", "-q", "-C", branch)
                sha = self.head()
                result = self.pre_push(f"HEAD {sha} refs/heads/{branch} {ZERO}\n")
                self.assertEqual(result.returncode, 1)
                self.assertTrue("보호" in result.stderr or "번호 없음" in result.stderr, result.stderr)


class FixtureTests(unittest.TestCase):
    """AC24 준비: QA 준비 도구의 격리 자체 점검(bash 래퍼는 QA 실행자가 Git Bash에서 같은 함수를 부른다)."""

    def test_f_pl_24_ac24_fixture_isolated(self):
        import tempfile

        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            x = Path(tmp) / "f24"
            fixture.build(x, "push")
            env = fixture.process_env(x)
            self.assertEqual(fixture.isolation_problems(x, env) + fixture.transport_problems(x, env), [])
            self.assertTrue((x / "workspace/api/qa-verify.sh").is_file())
            self.assertEqual((x / "verify.log").read_text(encoding="utf-8"), "")


if __name__ == "__main__":
    unittest.main()
