"""쓰기 전 진단 `init.py --workspace <경로> --diagnose [--answers <TOML>]` (F-PL-26 project-start 2·3절).

exit 0 = 로컬 준비 항목 전부 충족, 3 = 판정 불가·누락·보류가 하나라도 있음, 2 = 인자 충돌·잘못된 설정·읽기 오류.
원격은 늘 미확인으로 표시하고 exit에 넣지 않는다. 로컬 준비 0이어도 전체 완료가 아니다(--check와 이슈 확인 별도).

판단 기준(사람이 읽을 이유):
- 진단은 작업 공간·사용자 설정·Git 상태·refs·설정·파일을 바꾸지 않는다. 네트워크, 호스트 CLI, 패키지 설치,
  사용자 코드 실행도 하지 않는다. Git은 읽기 명령만 부르고 GIT_OPTIONAL_LOCKS=0으로 index 갱신도 막는다.
- 처음부터 모든 저장소를 갖추지 않아도 다음 할 일이 보이게 저장소마다 원인과 다음 행동을 낸다.
- 답 파일 [clone]에 주소가 있어도 자동으로 복제하지 않는다. 복제는 사용자가 고른 한 건만 --clone으로 한다.
- 중단된 복제가 남긴 임시 폴더는 알리기만 하고 지우지 않는다.
"""

from __future__ import annotations

import os
from pathlib import Path

import hook_guard
import push_policy
from clone import TEMP_MARK, clone_table
from common import hooks_connected
from hosts import origin_url, split_remote

REMOTE_NOTE = "진단은 원격·issue를 조회하지 않음 (원격 확인은 --check, issue는 호스트 조회로 사람이 확인)"


def find_configs(workspace: Path, core) -> list[Path]:
    found = []
    for folder in sorted(workspace.iterdir()):
        config = folder / "project.toml"
        if not config.is_file():
            continue
        repos = core.settings_table(core.load_toml(config, f"{folder.name}/project.toml"), "workspace").get("repos", [])
        if isinstance(repos, list) and folder.name in repos:
            found.append(config)
    return found


def locate(workspace: Path, answers: dict, core) -> tuple[str, Path | None, dict]:
    """(문서 저장소 이름, 설정 경로, 설정). 기존 설정이 하나면 그것이 우선, 모호하거나 답과 다르면 2."""
    wanted = answers.get("docs")
    if wanted is not None and not core.folder_name(wanted):
        raise core.StartError("답 형식 오류: docs")
    found = find_configs(workspace, core)
    if len(found) > 1:
        raise core.StartError(f"과제 설정 {len(found)}개 (모호)")
    if found:
        if wanted is not None and found[0].parent.name != wanted:
            raise core.StartError("답의 docs와 기존 과제 설정 위치가 다름")
        return found[0].parent.name, found[0], core.load_toml(found[0], "project.toml")
    docs = wanted or "docs"
    if (workspace / docs / "project.toml").exists():
        raise core.StartError(f"잘못된 설정: {docs}/project.toml (repos에 {docs} 없음 또는 읽을 수 없음)")
    return docs, None, {}


def registered(docs: str, settings: dict, answers: dict, clones: dict, core) -> list[str]:
    if settings:
        names = core.validate_settings(settings)
        try:
            push_policy.selection(settings)
        except push_policy.PolicyError as exc:
            raise core.StartError(exc.reason) from None
    else:
        repos = core.settings_table(answers, "workspace").get("repos", [])
        if not isinstance(repos, list) or not all(core.folder_name(name) for name in repos):
            raise core.StartError("답 형식 오류: workspace.repos")
        names = list(dict.fromkeys([docs, *repos]))
    outside = [name for name in clones if name not in names]
    if outside:
        raise core.StartError(f"답 [clone]에 등록 밖 이름: {', '.join(outside)}")
    return names


class Inspector:
    """저장소 하나의 로컬 준비 원인과 다음 행동. 읽기만 한다."""

    def __init__(self, core, workspace: Path, docs: str, config: Path | None, settings: dict, clones: dict):
        self.core, self.workspace, self.docs, self.config, self.settings, self.clones = (
            core, workspace, docs, config, settings, clones)
        self.selected = push_policy.selection(settings) if settings else []

    def causes(self, name: str) -> list[tuple[str, str]]:
        repo = self.workspace / name
        if not os.path.lexists(repo):
            return [self.missing(name)]
        if push_policy.linked(repo):
            return [("링크 경유 폴더", "실제 폴더로 둔 뒤 다시 진단")]
        if not self.core.is_git_repo(repo):
            return [("독립 Git 저장소 아님", "저장소 루트를 확인하거나 기존 원격을 --clone으로 받음")]
        if repo.resolve() == self.core.PLUGIN:
            return self.hook_causes(repo)  # 플러그인 자체는 안내 파일을 보지 않지만 훅 충돌은 본다.
        return [*self.local_causes(name, repo), *self.hook_causes(repo), *self.selected_causes(name, repo)]

    def missing(self, name: str) -> tuple[str, str]:
        if name in self.clones:
            # 스킬이 사용자에게 보일 이름·정규화한 호스트와 원격 경로·로컬 절대경로를 한 줄에 둔다(F-PL-26 2절 3).
            url = self.clones[name]
            if not push_policy.plain_https(url):
                # 인증 정보 등이 섞였을 수 있는 주소는 원문을 보이지 않는다(F-PL-26 AC21).
                return ("폴더 누락, 답 [clone] 주소 거절",
                        "인증 정보·질의·조각·제어 문자·상위 이동이 없는 HTTPS 주소로 고친 뒤 다시 진단")
            host, path = push_policy.remote_path(url)
            local = (self.workspace / name).absolute().as_posix()
            return ("폴더 누락, 복제 필요",
                    f"주소를 확인하고 --clone {name} --clone-url {url} (호스트 {host}, 경로 {path}, 위치 {local})")
        if name == self.docs:
            return ("문서 저장소 없음", "기존 문서 원격을 답 파일 [clone]에 적어 --clone 하거나, 새 Git 저장소를 만든 뒤 /project:init")
        return ("폴더 누락", f"기존 원격 주소를 답 파일 [clone] {name}에 적고 다시 진단")

    def local_causes(self, name: str, repo: Path) -> list[tuple[str, str]]:
        causes = []
        if push_policy.head_sha(repo) is None:
            causes.append(("커밋 없음", "/project:init 승인 절차(첫 커밋) 또는 기존 원격 복제"))
        if not self.settings:
            causes.append(("project.toml 없음", "/project:init 답 파일로 과제 설정을 만듦"))
        else:
            missing = [item for item in self.core.expected_files(self.workspace / self.docs, repo, self.settings)
                       if not (repo / item).is_file()]
            if missing:
                causes.append((f"안내 파일 없음 {', '.join(missing)}", "/project:init으로 만듦 (있는 파일은 덮지 않음)"))
        causes += self.origin_causes(name, repo)
        if self.config is not None and not hooks_connected(repo, self.core.PLUGIN, self.config):
            causes.append(("훅 연결 안 됨", "/project:init 또는 install.py로 연결"))
        return causes

    def origin_causes(self, name: str, repo: Path) -> list[tuple[str, str]]:
        url = origin_url(repo)
        if not url:
            return [("origin 없음", "기존 원격 주소로 git remote add origin <주소>")]
        causes = []
        expected = self.clones.get(name)
        if expected and url != expected:
            causes.append(("origin이 답 [clone] 주소와 다름", "대상 원격을 확인한 뒤 답 파일이나 origin을 고침"))
        host = str(self.core.settings_table(self.settings, "git").get("host", "")).lower()
        remote = split_remote(url)
        if host and (remote is None or remote[0] != host):
            causes.append(("origin 호스트가 [git] host와 다름", "대상 원격을 확인"))
        if push_policy.base_ref(repo) is None:
            causes.append(("기본 ref 없음 (refs/remotes/origin/HEAD)",
                           "원격을 확인하고 git fetch origin; git remote set-head origin --auto (새 원격이면 /project:init 첫 셋팅)"))
        return causes

    def hook_causes(self, repo: Path) -> list[tuple[str, str]]:
        reasons = hook_guard.conflicts(repo, self.core.PLUGIN / "harness/hooks", self.config)
        if not reasons:
            return []
        return [(f"훅 충돌 ({'; '.join(reasons)})", "기존 훅의 책임을 검토·조정한 뒤 다시 진단 (자동 교체 없음)")]

    def selected_causes(self, name: str, repo: Path) -> list[tuple[str, str]]:
        if name not in self.selected:
            return []
        if push_policy.command_of(self.settings, name) is None:
            return [(f"검증 명령 없음 ([verify].{name})", "project.toml에 단일 검증 명령을 적음")]
        try:
            ctx = push_policy.active(repo)
        except push_policy.PolicyError as exc:
            return [(f"검증 푸시 {exc.reason}", exc.action)]
        if ctx is None:
            return [("검증 푸시 설치 필요", "install.py(또는 /project:init)로 다시 설치")]
        if not push_policy.approved(ctx):
            return [("검증 명령 승인 필요", f"verify_push.py --repo {name} --plan <계획>으로 명령과 위치를 보고 --approve-command")]
        return []


def leftovers(workspace: Path) -> list[tuple[str, str, str]]:
    found = []
    for entry in sorted(os.listdir(workspace)):
        if entry.startswith(".") and TEMP_MARK in entry:
            name = entry[1:].split(TEMP_MARK, 1)[0]
            found.append((name, f"중단 잔여물 {(workspace / entry).as_posix()}", "내용을 확인한 뒤 사람이 정리 (자동 삭제 안 함)"))
    return found


def report(workspace: Path, names: list[str], inspector: Inspector, settings: dict) -> int:
    print(f"진단 (읽기 전용, 원격 미조회): {workspace.as_posix()}")
    needs = 0
    for name in names:
        causes = inspector.causes(name)
        needs += len(causes)
        print(f"준비됨 {name}" if not causes else "\n".join(f"준비 필요 {name}: {cause} → {action}" for cause, action in causes))
    for name, cause, action in leftovers(workspace):
        needs += 1
        print(f"준비 필요 {name}: {cause} → {action}")
    for name in names:
        print(f"원격 미확인 {name}: {REMOTE_NOTE}")
    pm = settings.get("plan", {}).get("pm_url") if isinstance(settings.get("plan"), dict) else None
    if not isinstance(pm, str) or not pm or pm.startswith("<"):
        print("안내: PM 주소 없음 ([plan] pm_url) — 후속 안내이며 진단 판정과 무관")
    print(f"로컬 준비: 안 됨 ({needs}건)" if needs else "로컬 준비: 됨 (원격은 미확인 — 전체 완료 아님)")
    return 3 if needs else 0


def run(args, core) -> int:
    """init.py가 넘긴 인자와 init 모듈(core)로 진단한다."""
    os.environ["GIT_OPTIONAL_LOCKS"] = "0"
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        raise core.StartError("workspace 폴더 없음")
    answers = core.load_toml(args.answers, "답 파일") if args.answers else {}
    clones = clone_table(answers, core)
    docs, config, settings = locate(workspace, answers, core)
    names = registered(docs, settings, answers, clones, core)
    return report(workspace, names, Inspector(core, workspace, docs, config, settings, clones), settings)
