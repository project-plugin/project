"""수락 시험 준비 도구 (F-PL-24·F-PL-26 project-start QA 시나리오 "준비" 절). 합성 값만 쓴다.

    sh <P>/harness/py -B project_start_fixture.py push|start|check <X>
    (보통은 같은 폴더의 project_start_fixture.sh로 부른다. 그 스크립트가 env.sh에 PATH 줄을 더한다.)

- push: F-PL-24 시나리오. workspace/{docs,api} 두 저장소를 origin(dev)에서 복제해 둔다. 플러그인 설치 전.
- start: F-PL-26 시나리오. workspace에는 docs만 복제하고 답 파일 [clone]에 api 주소를 둔다.
- check: 이미 만든 <X>의 격리를 스스로 점검한다. 통과면 `isolated`와 exit 0, 아니면 미확인 사유와 exit 1.

격리: HOME·USERPROFILE·Git 전역 설정은 <X> 안, 시스템 설정 끔, GIT_EXEC_PATH는 <X>/git-exec(합성 HTTPS 전송만),
PATH 앞의 합성 glab, 프록시는 닫힌 로컬 포트, 토큰 환경 변수 해제. 주소 재작성(insteadOf)은 쓰지 않는다.
"""

from __future__ import annotations

import json
import os
import shlex
import shutil
import stat
import subprocess
import sys
import tomllib
from pathlib import Path

sys.dont_write_bytecode = True
TESTS = Path(__file__).resolve().parent
PLUGIN = TESTS.parents[1]
sys.path.insert(0, str(TESTS))
from fake_cli import make_cli  # noqa: E402

HOST, GROUP, ACCOUNT, EMAIL = "qa.invalid", "team", "demo", "demo@qa.invalid"
NAMES = ("docs", "api")
URLS = {name: f"https://{HOST}/{GROUP}/{name}.git" for name in NAMES}
PLAN = ("https://qa.invalid/team/api/-/issues/12\n목표: 첫 요청의 응답 문구를 확인한다\n"
        "검증: 합성 요청 시험의 종료 코드를 확인한다\n")
CONFIG = """[project]
name = "qa"
title = "QA 합성 과제"

[workspace]
repos = ["docs", "api"]

[docs]
plans = "docs/plans/"

[git]
host = "qa.invalid"
group = "team"
ledger_repo = "docs"
merge = "human"
protected_branches = ["main", "dev"]
commit_pattern = '^\\[#\\d+\\] (feat|fix|docs|chore|refactor|test): .+'
identity = "demo <demo@qa.invalid>"
verified_push_repos = ["api"]

[data]
protected_globs = ["*.xlsx", "*.csv", "*.parquet"]
allow_globs = []
max_file_mb = 5

[verify]
api = "sh qa-verify.sh"

[plan]
"""
VERIFY_SCRIPT = """#!/bin/sh
# QA 합성 검증 명령: 저장소 밖 verify-exit 값으로 끝나고 실행 위치·전체 HEAD·종료 코드를 verify.log에 한 줄 더한다.
here=$(cd "$(dirname "$0")" && pwd)
code=$(cat "$here/../../verify-exit")
printf '%s %s %s\\n' "$here" "$(git -C "$here" rev-parse HEAD)" "$code" >> "$here/../../verify.log"
exit "$code"
"""
UNSET = ("GITLAB_TOKEN", "GITLAB_ACCESS_TOKEN", "OAUTH_TOKEN", "GH_TOKEN", "GITHUB_TOKEN", "GIT_DIR", "GIT_WORK_TREE",
         "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_CONFIG_COUNT",
         "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_SYSTEM", "GIT_ASKPASS", "SSH_ASKPASS", "GIT_SSH", "GIT_SSH_COMMAND",
         "GIT_NAMESPACE", "GIT_PROXY_COMMAND")


def posix(path: Path) -> str:
    return path.as_posix()


def environment(x: Path) -> dict[str, str]:
    """격리 환경 변수(경로는 Windows에서도 / 표기). PATH는 셸마다 표기가 달라 따로 붙인다."""
    home = x / "home"
    env = {
        "HOME": posix(home), "USERPROFILE": str(home), "XDG_CONFIG_HOME": posix(home / ".config"),
        "GLAB_CONFIG_DIR": posix(home / ".config/glab-cli"),
        "GIT_CONFIG_GLOBAL": posix(x / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1", "GIT_EXEC_PATH": posix(x / "git-exec"),
        "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", "PYTHONDONTWRITEBYTECODE": "1",
        "FAKE_GIT_MAP": posix(x / "transport.map"), "FAKE_LOG": posix(x / "transport.log"),
        "FAKE_MODE": posix(x / "mode"), "FAKE_HOST_STATE": posix(x / "host.json"),
        "no_proxy": "", "NO_PROXY": "",
    }
    for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "all_proxy"):
        env[name] = "http://127.0.0.1:9"  # 닫힌 로컬 포트: 대역을 벗어난 HTTP 요청은 밖으로 나가지 못한다.
    return env


def process_env(x: Path) -> dict[str, str]:
    env = {key: value for key, value in os.environ.items() if key not in UNSET}
    env.update(environment(x))
    env["PATH"] = f"{x / 'bin'}{os.pathsep}{os.environ.get('PATH', '')}"
    return env


def run(args: list[str], env: dict, cwd: Path | None = None) -> str:
    result = subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", check=False)
    if result.returncode:
        raise RuntimeError(f"준비 실패: {' '.join(args[:3])} … exit {result.returncode}: {result.stderr.strip()[:300]}")
    return result.stdout


def remove_tree(path: Path) -> None:
    def writable(function, name, _):
        os.chmod(name, stat.S_IWRITE)
        function(name)

    shutil.rmtree(path, onerror=writable)  # Python 3.11 호환


def tools(x: Path) -> None:
    (x / "gitconfig").write_text(
        f"[user]\n\tname = {ACCOUNT}\n\temail = {EMAIL}\n[init]\n\tdefaultBranch = dev\n"
        "[commit]\n\tgpgsign = false\n[core]\n\tautocrlf = false\n", encoding="utf-8")
    helpers = x / "git-exec"
    helpers.mkdir()
    for scheme in ("https", "http", "ftp", "ftps"):
        target = helpers / f"git-remote-{scheme}"
        target.write_bytes((TESTS / "fake_git_remote.sh").read_bytes().replace(b"\r\n", b"\n"))
        target.chmod(0o755)
    make_cli(x / "bin", "glab", TESTS / "fake_glab.py")


def seed(x: Path, env: dict) -> None:
    """두 bare의 dev에 init 필수 파일이 이미 있는 상태(첫 셋팅 완료, 열린 셋팅 MR 없음)를 만든다."""
    sys.path.insert(0, str(PLUGIN / "tools/init"))
    import init  # 견본 문서는 init과 같은 함수로 만든다(다시 부르면 `건너뜀`이 되게).

    work = x / "seed"
    docs, api = work / "docs", work / "api"
    for repo in (docs, api):
        repo.mkdir(parents=True)
        run(["git", "init", "-q", "-b", "dev", str(repo)], env)
    (docs / "project.toml").write_text(CONFIG, encoding="utf-8", newline="\n")
    (docs / "plans").mkdir()
    (docs / "plans/first.md").write_text(PLAN, encoding="utf-8", newline="\n")
    (api / "qa-verify.sh").write_text(VERIFY_SCRIPT, encoding="utf-8", newline="\n")
    settings = tomllib.loads(CONFIG)
    report: list[str] = []
    init.write_documents(docs, [docs, api], PLUGIN, settings, report)
    init.write_copies(docs, PLUGIN, False, report, [])
    empty = work / "no-hooks"
    empty.mkdir()
    for name, repo in (("docs", docs), ("api", api)):
        run(["git", "-C", str(repo), "add", "-A"], env)
        run(["git", "-C", str(repo), "-c", f"core.hooksPath={empty}", "commit", "-q", "-m", f"[#1] chore: {name} 합성 시작"], env)
        run(["git", "-C", str(repo), "push", "-q", str(x / f"{name}.git"), "HEAD:refs/heads/dev"], env)
    remove_tree(work)


def host_state(x: Path) -> dict:
    return {
        "host": HOST, "account": ACCOUNT, "group": GROUP, "labels": ["feature", "bugfix", "hotfix", "docs", "chore"],
        "repos": {f"{GROUP}/{name}": posix(x / f"{name}.git") for name in NAMES},
        "protected": {f"{GROUP}/{name}": ["main", "dev"] for name in NAMES},
        "issues": {f"{GROUP}/api": [{"iid": 12, "title": "첫 요청 응답 확인", "state": "opened", "author": ACCOUNT}]},
    }


def env_script(x: Path) -> str:
    lines = ["# 합성 QA 환경 (project_start_fixture). source로 읽는다. PATH 줄은 셸 표기로 아래에 붙는다."]
    lines += [f"unset {name}" for name in UNSET]
    lines += [f"export {key}={shlex.quote(value)}" for key, value in environment(x).items()]
    return "\n".join(lines) + "\n"


def build(x: Path, kind: str) -> None:
    if x.exists() and any(x.iterdir()):
        raise RuntimeError(f"준비 실패: {posix(x)}가 비어 있지 않음 (재시험은 새 RUN으로)")
    x.mkdir(parents=True, exist_ok=True)
    (x / "home/.config").mkdir(parents=True)
    tools(x)
    env = process_env(x)
    (x / "mode").write_text("online\n", encoding="utf-8")
    (x / "host.json").write_text(json.dumps(host_state(x), ensure_ascii=False), encoding="utf-8")
    (x / "transport.map").write_text("".join(f"{URLS[n]}\t{posix(x / f'{n}.git')}\n" for n in NAMES), encoding="utf-8",
                                     newline="\n")
    for name in NAMES:
        run(["git", "init", "-q", "--bare", "-b", "dev", str(x / f"{name}.git")], env)
    seed(x, env)
    workspace = x / "workspace"
    workspace.mkdir()
    scratch = {**env, "FAKE_LOG": posix(x / "prepare.log")}  # 준비용 전송은 시나리오 로그에 넣지 않는다.
    for name in NAMES if kind == "push" else ("docs",):
        run(["git", "clone", "-q", URLS[name], str(workspace / name)], scratch)
    if kind == "start":
        (x / "answers.toml").write_text(
            f'docs = "docs"\nassignee = "{ACCOUNT}"\n\n[clone]\napi = "{URLS["api"]}"\n', encoding="utf-8")
    (x / "verify-exit").write_text("0\n", encoding="utf-8")
    (x / "verify.log").write_text("", encoding="utf-8")
    (x / "transport.log").write_text("", encoding="utf-8")
    (x / "env.sh").write_text(env_script(x), encoding="utf-8", newline="\n")


def inside(x: Path, value: str) -> bool:
    try:
        return Path(value).resolve().is_relative_to(x.resolve())
    except (OSError, ValueError):
        return False


def probe(args: list[str], env: dict, cwd: Path) -> int:
    # Windows는 부모 프로세스의 PATH로 실행 파일을 찾는다. 격리한 PATH에서 먼저 찾아 실제 glab이 불리지 않게 한다.
    found = shutil.which(args[0], path=env.get("PATH"))
    if found is None:
        return 127
    return subprocess.run([found, *args[1:]], cwd=cwd, env=env, capture_output=True, check=False).returncode


def isolation_problems(x: Path, env: dict) -> list[str]:
    problems = [f"{key} 격리 안 됨" for key in ("HOME", "USERPROFILE", "GIT_CONFIG_GLOBAL", "GIT_EXEC_PATH")
                if not inside(x, env.get(key, ""))]
    problems += [f"{key} 남음" for key in UNSET if env.get(key)]
    if env.get("GIT_CONFIG_NOSYSTEM") != "1":
        problems.append("Git 시스템 설정이 켜져 있음")
    # 저장소 설정이 끼지 않게 <X>(저장소 아님)에서 읽는다.
    origins = subprocess.run(["git", "config", "--list", "--show-origin"], cwd=x, env=env, capture_output=True,
                             text=True, check=False).stdout.splitlines()
    outside = {line[5:].split("\t")[0] for line in origins if line.startswith("file:")}
    problems += [f"격리 밖 Git 설정 파일 {name}" for name in sorted(outside) if not inside(x, name)]
    if not inside(x, subprocess.run(["git", "--exec-path"], env=env, capture_output=True, text=True, check=False).stdout.strip()):
        problems.append("git --exec-path가 격리 밖")
    found = shutil.which("glab", path=env.get("PATH"))
    if not found or not inside(x, found):
        problems.append("glab이 합성 대역이 아님")
    return problems


def transport_problems(x: Path, env: dict) -> list[str]:
    log = x / "check.log"
    log.write_text("", encoding="utf-8")
    env = {**env, "FAKE_LOG": posix(log)}  # 점검 호출은 시나리오 전송 로그와 따로 둔다.
    expected = [
        (["git", "ls-remote", URLS["api"]], 0, "허용 주소 전송"),
        (["git", "ls-remote", "https://example.com/zz/x.git"], None, "허용 밖 HTTPS 거절"),
        (["git", "ls-remote", f"http://{HOST}/{GROUP}/api.git"], None, "HTTP 거절"),
        (["glab", "auth", "status", "--hostname", HOST], 0, "호스트 대역 인증"),
        (["glab", "api", "--hostname", "gitlab.com", "user"], None, "허용 밖 호스트 거절"),
        (["glab", "api", "--hostname", HOST, "-X", "POST", "groups/team/labels", "-f", "name=zz"], None, "쓰기 거절"),
    ]
    problems = []
    for args, code, label in expected:
        result = probe(args, env, x)
        if (code is not None and result != code) or (code is None and result == 0):
            problems.append(f"{label} 실패 (exit {result})")
    text = log.read_text(encoding="utf-8")
    for needle in ("example.com/zz/x.git\tgit-upload-pack\t거절", f"http://{HOST}", "gitlab.com\tGET user\t거절", "거절 (쓰기)"):
        if needle not in text:
            problems.append(f"대역 기록 없음: {needle}")
    return problems


def check(x: Path) -> int:
    env = dict(os.environ)
    if not (x / "env.sh").is_file():
        print(f"미확인: {posix(x)}에 준비 결과 없음")
        return 1
    problems = isolation_problems(x, env) + transport_problems(x, env)
    if problems:
        print("미확인: " + "; ".join(problems))
        return 1
    print("isolated")
    return 0


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("push", "start", "check"):
        print("사용: project_start_fixture.py push|start|check <X>", file=sys.stderr)
        return 2
    x = Path(argv[1]).absolute()
    if argv[0] == "check":
        return check(x)
    try:
        build(x, argv[0])
    except (RuntimeError, OSError) as exc:
        print(f"미확인: {exc}", file=sys.stderr)
        return 1
    print(f"준비됨 {argv[0]}: {posix(x)} (source {posix(x / 'env.sh')})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
