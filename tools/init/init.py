"""Initialize a workspace from answers, without prompting or committing."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from urllib.parse import quote, urlsplit

PLUGIN = Path(__file__).resolve().parents[2]
TEMPLATES = PLUGIN / "templates"
PERSONAL = Path.home() / ".config/project"

# CP-28: Configuration inputs and generated documents.
REQUIRED = {
    "project": ("name",),
    "workspace": ("repos",),
    "git": ("host", "group", "ledger_repo"),
}
DEFAULT_OVERRIDES = {
    "git": ("merge", "protected_branches", "commit_pattern"),
    "data": ("protected_globs", "allow_globs", "max_file_mb"),
    "design": ("system",),
}
SITEMAP_FILE = "SITEMAP.md"
DOC_FILES = ("CLAUDE.md", "AGENTS.md", SITEMAP_FILE, "operations/git-workflow.md")
REPO_FILES = ("CLAUDE.md", "AGENTS.md")
PERSONAL_FILES = ("user.toml", "models.toml")
LABELS = {
    "feature": "#1f75cb",
    "bugfix": "#d73a4a",
    "hotfix": "#b60205",
    "docs": "#0075ca",
    "chore": "#6e7781",
}
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


class StartError(ValueError):
    """An input error whose diagnostic contains no input file contents."""


def command(*args: str, cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
            encoding="utf-8", errors="replace", timeout=60, check=False,
        )
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "")
    except OSError:
        return subprocess.CompletedProcess(args, 127, "", "")


def git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return command("git", "-c", "core.precomposeunicode=false", *args, cwd=repo)


def folder_name(value: object) -> bool:
    return isinstance(value, str) and value not in ("", ".", "..") and Path(value).name == value and value.isprintable()


def load_toml(path: Path, label: str) -> dict:
    try:
        with path.open("rb") as source:
            return tomllib.load(source)
    except (OSError, ValueError):
        raise StartError(f"읽을 수 없음: {label}") from None


def template(name: str) -> str:
    return (TEMPLATES / name).read_text(encoding="utf-8")


def choose_plugin(workspace: Path, choice: str | None) -> Path:
    def candidate(folder: Path) -> bool:
        return (folder / "harness/install.py").is_file() and (folder / "STRUCTURE.md").is_file()

    if choice is None:
        candidates = sorted(folder.name for folder in workspace.iterdir() if candidate(folder))
        if len(candidates) != 1:
            raise StartError(f"Plugin 후보 {len(candidates)}개: --plugin 필요 ({', '.join(candidates)})")
        choice = candidates[0]
    if not folder_name(choice) or not candidate(workspace / choice):
        raise StartError("Plugin 폴더 없음")
    plugin = workspace / choice
    if plugin.resolve() != PLUGIN:
        raise StartError("도구와 Plugin 폴더가 다름")
    return plugin


def report_path(requested: Path, workspace: Path, answers: Path) -> Path:
    path = requested.resolve()
    if path == answers.resolve() or (requested.exists() and answers.exists() and requested.samefile(answers)):
        raise StartError("보고 경로 겹침")
    if requested.exists() or requested.is_symlink():
        raise StartError("보고 파일 있음")
    if any(path.is_relative_to(root) for root in (workspace, PERSONAL.resolve(), PLUGIN)):
        raise StartError("보고 경로 겹침")
    if requested.absolute().is_relative_to(workspace):
        raise StartError("보고 경로 겹침")
    return path


def settings_table(settings: dict, name: str) -> dict:
    table = settings.get(name, {})
    if not isinstance(table, dict):
        raise StartError(f"설정 형식 오류: {name}")
    return table


def sitemap_path(docs: Path, settings: dict) -> Path:
    sitemap = settings_table(settings, "docs").get("sitemap", f"{docs.name}/{SITEMAP_FILE}")
    if not isinstance(sitemap, str) or not sitemap or not sitemap.isprintable():
        raise StartError("설정 형식 오류: docs.sitemap")
    return docs.parent / sitemap


def toml_value(value: object) -> str:
    # JSON string and array literals also work in TOML for these template types.
    return json.dumps(value, ensure_ascii=False).replace("\x7f", r"\u007f")


def create_project(answers: dict, docs: str) -> str:
    overrides = {}
    for table, keys in (*REQUIRED.items(), *DEFAULT_OVERRIDES.items()):
        provided = settings_table(answers, table)
        for key in keys:
            if key in provided:
                overrides[table, key] = provided[key]
    for table, key in (("project", "name"), ("project", "title"), ("git", "host"), ("git", "group"), ("git", "ledger_repo")):
        provided = settings_table(answers, table)
        if key not in provided or provided[key] == "":
            raise StartError(f"답 없음: {table}.{key}")
        overrides[table, key] = provided[key]
    overrides.setdefault(("workspace", "repos"), [docs])

    text = template("project.toml")
    defaults = tomllib.loads(text)
    output = []
    section = ""
    for line in text.splitlines(keepends=True):
        if line.startswith("["):
            section = line.strip()[1:-1]
        match = re.match(r"(\w+) = ", line)
        if match:
            line = project_line(section, match[1], line, overrides, defaults, docs)
        output.append(line)
    return "".join(output)


def project_line(section: str, key: str, line: str, overrides: dict, defaults: dict, docs: str) -> str:
    default = defaults[section][key]
    if (section, key) in overrides:
        value = overrides[section, key]
        if type(value) is not type(default) or isinstance(value, list) and not all(isinstance(item, str) for item in value):
            raise StartError(f"답 형식 오류: {section}.{key}")
        return f"{key} = {toml_value(value)}\n"
    if section == "docs" and isinstance(default, str) and default.startswith("docs/"):
        return f"{key} = {toml_value(docs + default[4:])}\n"
    return line


def validate_settings(settings: dict) -> list[str]:
    for section, keys in REQUIRED.items():
        table = settings_table(settings, section)
        for key in keys:
            value = table.get(key)
            if value is None or value == "":
                raise StartError(f"필수 키 없음: {section}.{key}")
            if isinstance(value, str) and value.startswith("<") and value.endswith(">"):
                raise StartError(f"견본 값 그대로: {section}.{key}")
            expected_type = list if key == "repos" else str
            if not isinstance(value, expected_type):
                raise StartError(f"설정 형식 오류: {section}.{key}")
    repos = settings["workspace"]["repos"]
    if not all(folder_name(repo) for repo in repos):
        raise StartError("설정 형식 오류: workspace.repos")
    for key in ("host", "group", "ledger_repo"):
        if not re.fullmatch(r"[A-Za-z0-9._:/-]+", settings["git"][key]):
            raise StartError(f"설정 형식 오류: git.{key}")
    return list(dict.fromkeys(repos))


def document_repo(workspace: Path, answers: dict, plugin: Path) -> Path:
    name = answers.get("docs")
    if not folder_name(name):
        raise StartError("답 없음: docs")
    docs = workspace / name
    if docs.resolve() == plugin.resolve():
        raise StartError("문서 저장소 = Plugin 폴더")
    if not docs.is_dir() or docs.resolve().parent != workspace:
        raise StartError("문서 저장소 폴더 없음")
    return docs


def same_file(first: Path, second: Path) -> bool:
    # Git and Python can spell the same path with different Unicode normalization.
    try:
        return first.samefile(second)
    except OSError:
        return False


def is_git_repo(repo: Path) -> bool:
    if not (repo / ".git").exists():
        return False
    result = git(repo, "rev-parse", "--show-toplevel")
    return result.returncode == 0 and same_file(Path(result.stdout.rstrip("\n")), repo)


def markdown_sections(text: str, placeholders: frozenset[tuple[int, str, int]] = frozenset()) -> dict:
    sections = {(0, "", 0): []}
    counts = {}
    current = sections[0, "", 0]
    fence = ""
    visible_level = 6
    for line in text.splitlines(keepends=True):
        delimiter = FENCE.match(line)
        if delimiter:
            marker, tail = delimiter.groups()
            if not fence:
                fence = marker
            elif marker.startswith(fence) and not tail.strip():
                fence = ""
        heading = HEADING.match(line.rstrip("\r\n")) if not fence else None
        if heading:
            level = len(line.lstrip().split()[0])
            if level > visible_level:
                # Subheadings in a filled placeholder belong to its body.
                continue
            key = (level, heading[1])
            occurrence = counts.get(key, 0)
            counts[key] = occurrence + 1
            section = (*key, occurrence)
            current = sections.setdefault(section, [])
            visible_level = level if section in placeholders else 6
        current.append(line)
    return sections


def difference(expected: str, existing: str) -> str | None:
    if expected == existing:
        return None
    wanted = markdown_sections(expected)
    placeholders = frozenset(
        key for key, lines in wanted.items() if key[0] and "".join(lines[1:]).strip() == "<사람이 채움>"
    )
    found = markdown_sections(existing, placeholders)
    names = []
    for key, lines in wanted.items():
        if key in placeholders and key in found:
            continue
        if lines != found.get(key):
            names.append(key[1] or "머리말")
    extra = len(found.keys() - wanted.keys())
    if not names and not extra and list(wanted) == list(found):
        return None
    return f"(견본 절: {', '.join(names) or '없음'}; 견본에 없는 절 {extra}개)"


def write_file(path: Path, text: str, display: str, report: list[str], *, compare: bool = False) -> bool:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8", newline="") as target:
            target.write(text)
    except FileExistsError:
        if not path.is_file():
            report.append(f"실패 {display}")
            return False
        if compare:
            try:
                changed = difference(text, path.read_bytes().decode("utf-8"))
            except UnicodeError:
                changed = "(견본 절: 읽을 수 없음; 견본에 없는 절 0개)"
            if changed:
                report.append(f"다름 {display} {changed}")
                return False
        report.append(f"건너뜀 {display}")
        return False
    report.append(f"만듦 {display}")
    return True


def save_file(root: Path, path: Path, text: str, display: str, report: list[str], *, compare: bool = False) -> bool:
    try:
        # Resolve parent aliases before restricting new files to the work tree.
        parent = path.parent.resolve()
        real_root = root.resolve()
        if parent.is_relative_to(real_root) and ".git" not in parent.relative_to(real_root).parts:
            return write_file(path, text, display, report, compare=compare)
    except OSError:
        pass
    report.append(f"실패 {display}")
    return False


def write_personal(answers: dict, report: list[str]) -> None:
    for name in PERSONAL_FILES:
        content = template(name)
        if name == "user.toml" and answers.get("assignee"):
            content = re.sub(
                r"^# assignee = .*",
                lambda _: f"assignee = {toml_value(answers['assignee'])}",
                content,
                flags=re.MULTILINE,
            )
        save_file(PERSONAL, PERSONAL / name, content, f"~/.config/project/{name}", report)


def markdown_link(path: str) -> str:
    return quote(path, safe="/._-~")


def write_documents(
    docs: Path, repos: list[Path], plugin: Path, settings: dict, report: list[str],
) -> dict[Path, list[str]]:
    sitemap = sitemap_path(docs, settings)
    inside = sitemap.resolve().is_relative_to(docs.resolve())
    sitemap_relative = os.path.relpath(sitemap, docs)
    use_sitemap = inside or sitemap.is_file()
    if not inside:
        report.append("사람 몫 작업 지도 없음: [docs] sitemap" if not use_sitemap else "사람 몫 작업 지도 관리: [docs] sitemap")
    replacements = {
        "docs": docs.name,
        "plugin": plugin.name,
        "sitemap_import": f"@{sitemap_relative}\n" if use_sitemap else "",
        "sitemap_link": f"\n작업은 [작업 지도]({markdown_link(sitemap_relative)})에서 찾는다.\n" if use_sitemap else "",
    }
    created = {docs: []}
    for name in DOC_FILES:
        if name == SITEMAP_FILE and not inside:
            continue
        output = sitemap_relative if name == SITEMAP_FILE else name
        save_document(docs, "docs", name, output, replacements, report, created[docs])
    for repo in implementation_repos(repos, docs, plugin):
        created[repo] = []
        for name in REPO_FILES:
            save_document(repo, "repo", name, name, replacements, report, created[repo])
    return created


def save_document(
    repo: Path, folder: str, name: str, output: str, replacements: dict, report: list[str], created: list[str],
) -> None:
    values = replacements
    if name != "CLAUDE.md":
        values = dict(replacements, docs=markdown_link(replacements["docs"]), plugin=markdown_link(replacements["plugin"]))
    text = template(f"{folder}/{name}").format_map(values)
    if save_file(repo, repo / output, text, f"{repo.name}/{output}", report, compare=True):
        created.append(output)


def git_repos(workspace: Path, names: list[str], report: list[str]) -> list[Path]:
    repos = []
    for name in names:
        repo = workspace / name
        if not repo.is_dir():
            report.append(f"사람 몫 {name}: 폴더 없음 (clone 필요)")
        elif not is_git_repo(repo):
            report.append(f"사람 몫 {name}: git 저장소 아님")
        else:
            repos.append(repo)
    return repos


def implementation_repos(repos: list[Path], docs: Path, plugin: Path) -> list[Path]:
    excluded = {docs.resolve(), plugin.resolve()}
    return [repo for repo in repos if repo.resolve() not in excluded]


def connect_hooks(plugin: Path, config: Path, repos: list[Path], report: list[str]) -> None:
    install = command(sys.executable, str(plugin / "harness/install.py"), str(config))
    if install.returncode:
        report.append(f"실패 install.py exit {install.returncode}")
    expected = {"core.hooksPath": plugin / "harness/hooks", "project.config": config}
    for repo in repos:
        matches = []
        for key, path in expected.items():
            actual = git(repo, "config", "--path", "--get", key)
            matches.append(actual.returncode == 0 and same_file(repo / actual.stdout.rstrip("\n"), path))
        report.append(f"{'연결' if all(matches) else '실패'} {repo.name}")


def glab(*args: str) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    # CP-29: Use the local glab login instead of a master-operation token.
    for name in ("GITLAB_TOKEN", "GITLAB_ACCESS_TOKEN", "OAUTH_TOKEN"):
        env.pop(name, None)
    return command("glab", *args, env=env)


def api(host: str, endpoint: str, *options: str) -> subprocess.CompletedProcess:
    return glab("api", "--hostname", host, *options, endpoint)


def response(result: subprocess.CompletedProcess) -> object:
    if result.returncode == 0:
        try:
            return json.loads(result.stdout)
        except ValueError:
            pass
    return None


def missing_labels(host: str, endpoint: str) -> list[str] | None:
    missing = []
    failed = False
    for label in LABELS:
        data = response(api(host, f"{endpoint}?search={label}"))
        if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
            failed = True
        elif not any(item.get("name") == label for item in data):
            missing.append(label)
    return None if failed else missing


def approval_difference(args: argparse.Namespace, group: str, user: str, missing: list[str]) -> str | None:
    approved_labels = {label.strip() for label in args.approve_labels.split(",") if label.strip()}
    for dimension, actual, approved in (
        ("그룹", group, args.approve_group),
        ("계정", user, args.approve_account),
        ("라벨", set(missing), approved_labels),
    ):
        if actual != approved:
            return dimension
    return None


def apply_labels(
    host: str, group: str, endpoint: str, missing: list[str], args: argparse.Namespace, report: list[str],
) -> None:
    if not missing:
        return
    data = response(api(host, "user"))
    username = data.get("username") if isinstance(data, dict) else None
    if not isinstance(username, str) or not username or not username.isprintable():
        report.append("실패 GitLab 계정 조회")
        return
    target = f"{host}/{group}"
    report.extend((
        f"GitLab 쓰기 계정: {username}",
        f"GitLab 쓰기 대상: {target}",
        f"만들 라벨: {', '.join(missing)}",
    ))
    if not args.create_labels:
        report.append("사람 몫 라벨: 승인 뒤 유형 라벨 생성")
        return
    mismatch = approval_difference(args, target, username, missing)
    if mismatch:
        report.append(f"승인과 다름: {mismatch}")
        return
    # CP-29: The only GitLab write, gated by the recalculated approval.
    for label in missing:
        result = api(host, endpoint, "-X", "POST", "-f", f"name={label}", "-f", f"color={LABELS[label]}")
        report.append(f"{'실패' if result.returncode else '만듦'} 라벨 {label}")


def gitlab(host: str, group: str, args: argparse.Namespace, report: list[str]) -> bool:
    auth = glab("auth", "status", "--hostname", host)
    if auth.returncode:
        report.extend(("GitLab 조회 미확인 (glab 인증 없음)", "사람 몫 glab 인증 뒤 다시 부름"))
        return False
    endpoint = f"groups/{quote(group, safe='')}"
    result = api(host, endpoint)
    if result.returncode:
        if result.stderr.rstrip().endswith("(HTTP 404)"):
            report.extend(("GitLab 조회 미확인 (그룹 없음)", "사람 몫 그룹 확인 뒤 다시 부름"))
        else:
            report.append("실패 그룹 조회")
        return False
    missing = missing_labels(host, f"{endpoint}/labels")
    if missing is None:
        report.append("실패 라벨 조회")
    else:
        apply_labels(host, group, f"{endpoint}/labels", missing, args, report)
    return True


def default_branch(repo: Path, host: str, group: str) -> str:
    remote = git(repo, "remote", "get-url", "origin").stdout.strip()
    if "://" in remote:
        try:
            url = urlsplit(remote)
            path = url.path.strip("/") if url.netloc.rsplit("@", 1)[-1] == host else ""
        except ValueError:
            path = ""
    else:
        match = re.fullmatch(r"(?:[^@]+@)?([^:]+):(.+)", remote)
        path = match[2] if match and match[1] == host else ""
    project = quote((path or f"{group}/{repo.name}").removesuffix(".git"), safe="")
    data = response(api(host, f"projects/{project}"))
    branch = data.get("default_branch") if isinstance(data, dict) else None
    return f"origin/{branch}" if isinstance(branch, str) and branch and branch.isprintable() else "미확인"


def report_repository(
    repo: Path, created: list[str], host: str, group: str, authenticated: bool, report: list[str],
) -> None:
    if not created:
        return
    if git(repo, "rev-parse", "--verify", "HEAD").returncode:
        next_step = "첫 커밋 예외 가능"
    else:
        branch = default_branch(repo, host, group) if authenticated else "미확인"
        next_step = f"issue 1(유형 docs 또는 chore) → branch <유형>/<issue 번호>-<계정> ({branch}에서)"
    report.append(f"사람 몫 저장소 {repo.name}: 만든 파일 {', '.join(created)} — {next_step}")


def has_assignee() -> bool:
    try:
        assignee = load_toml(PERSONAL / "user.toml", "user.toml").get("assignee")
        return isinstance(assignee, str) and bool(assignee.strip()) and not assignee.startswith("<")
    except StartError:
        return False


def handoff(docs: Path, plugin: Path, repos: list[Path], settings: dict, report: list[str]) -> None:
    readme = plugin / "README.md"
    readme_link = f"{readme}#새-과제에-붙이기"
    report.extend((
        "사람 몫 [verify]·[plugin]·[domain] 확인",
        "사람 몫 [plan] plan 스킬 전에 채움",
        "사람 몫 [git] identity 확인",
        "사람 몫 ~/.config/project/models.toml 확인",
        f"사람 몫 툴 연결 (Codex·Antigravity): {readme_link}",
        f"사람 몫 화면 도구 설치: {readme_link} 4번",
        f"사람 몫 봇 토큰: {readme_link} 5번",
    ))
    if not has_assignee():
        report.append("사람 몫 ~/.config/project/user.toml assignee 확인")
    for key, value in settings_table(settings, "docs").items():
        if key != "sitemap" and isinstance(value, str) and value and not (docs.parent / value).exists():
            report.append(f"사람 몫 문서 경로 없음: [docs] {key}")
    # CP-29: CI connections remain instructions for implementation repositories.
    for repo in implementation_repos(repos, docs, plugin):
        ci = repo / ".gitlab-ci.yml"
        if not ci.is_file() or "ci/mr-body.yml" not in ci.read_text(encoding="utf-8", errors="replace"):
            report.append(f"사람 몫 {repo.name} CI: ci/mr-body.yml 머리말대로 ({plugin / 'ci/mr-body.yml'})")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="답 파일로 새 과제를 셋팅한다.")
    for param in ("workspace", "answers", "report"):
        parser.add_argument(f"--{param}", required=True, type=Path)
    parser.add_argument("--plugin")
    parser.add_argument("--create-labels", action="store_true")
    for param in ("group", "account", "labels"):
        parser.add_argument(f"--approve-{param}")
    return parser.parse_args()


def prepare(args: argparse.Namespace) -> tuple:
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        raise StartError("workspace 폴더 없음")
    path = report_path(args.report, workspace, args.answers)
    if args.create_labels and any(value is None for value in (args.approve_group, args.approve_account, args.approve_labels)):
        raise StartError("승인 인자 셋 필요")
    answers = load_toml(args.answers, "답 파일")
    plugin = choose_plugin(workspace, args.plugin)
    docs = document_repo(workspace, answers, plugin)
    config = docs / "project.toml"
    if config.exists() or config.is_symlink():
        project_text = ""
        settings = load_toml(config, "project.toml")
    else:
        project_text = create_project(answers, docs.name)
        settings = tomllib.loads(project_text)
    names = validate_settings(settings)
    if docs.name not in names:
        raise StartError("문서 저장소가 repos에 없음")
    if not is_git_repo(docs):
        raise StartError("문서 저장소가 git 아님")
    validate_paths(workspace, docs, plugin, config, names, settings)
    if not (PERSONAL / "user.toml").exists() and "assignee" in answers and not isinstance(answers["assignee"], str):
        raise StartError("답 형식 오류: assignee")
    return path, workspace, plugin, docs, answers, names, settings, project_text


def validate_paths(workspace: Path, docs: Path, plugin: Path, config: Path, names: list[str], settings: dict) -> None:
    if config.resolve().parent != docs.resolve():
        raise StartError("project.toml 경로 오류")
    for name in names:
        path = (workspace / name).resolve()
        if not path.is_relative_to(workspace) and path != plugin.resolve():
            raise StartError("설정 경로 오류: workspace.repos")
    fixed_paths = [config, *(docs / name for name in DOC_FILES if name != SITEMAP_FILE)]
    destination = sitemap_path(docs, settings).resolve()
    root = docs.resolve()
    if destination in {root, *(path.resolve() for path in fixed_paths)}:
        raise StartError("설정 경로 겹침: docs.sitemap")
    if destination.is_relative_to(root) and ".git" in destination.relative_to(root).parts:
        raise StartError("설정 경로 오류: docs.sitemap")


def initialize(args: argparse.Namespace, prepared: tuple, report: list[str]) -> None:
    _, workspace, plugin, docs, answers, names, settings, project_text = prepared
    config = docs / "project.toml"
    config_created = save_file(docs, config, project_text, f"{docs.name}/project.toml", report)
    if project_text and not config_created:
        report.append("실패 새 project.toml 확인")
        return
    repos = git_repos(workspace, names, report)
    created = write_documents(docs, repos, plugin, settings, report)
    if config_created:
        created[docs].insert(0, "project.toml")
    write_personal(answers, report)
    connect_hooks(plugin, config, repos, report)
    host, group = settings["git"]["host"], settings["git"]["group"]
    authenticated = gitlab(host, group, args, report)
    handoff(docs, plugin, repos, settings, report)
    for repo, files in created.items():
        report_repository(repo, files, host, group, authenticated, report)


def main() -> int:
    args = parse_args()
    try:
        prepared = prepare(args)
        target = prepared[0].open("x", encoding="utf-8", newline="")
    except StartError as exc:
        print(str(exc))
        return 2
    except FileExistsError:
        print("보고 파일 있음")
        return 2
    except (OSError, ValueError, RuntimeError):
        print("시작 경로 또는 설정을 읽을 수 없음")
        return 2
    report = []
    with target:
        try:
            initialize(args, prepared, report)
        except (OSError, ValueError, RuntimeError):
            report.append("실패 파일 처리")
        result = "\n".join(report) + "\n"
        target.write(result)
    sys.stdout.write(result)
    return int(any(line.startswith(("실패 ", "승인과 다름:")) for line in report))


if __name__ == "__main__":
    sys.exit(main())
