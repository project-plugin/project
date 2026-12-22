"""Initialize a workspace from answers and, after plan approval, set up its repositories (F-PL-24, F-PL-26)."""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import secrets
import sys
import tomllib
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    from common import command, git, hooks_connected
    from check import check
    from hosts import adapter_for, origin_url, split_remote
    from remote import STAGES, Context, Repo, plan
    import clone
    import diagnose
    import guard
except ImportError:  # This file copied alone (F-PL-24 AC17): plugin_root stops before any use.
    command = git = hooks_connected = check = adapter_for = origin_url = split_remote = STAGES = Context = Repo = plan = None
    clone = diagnose = guard = None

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
# Work-method copy (#69): plugin file -> file under COPY_DIR of the document repository. CLAUDE.md files import it.
COPY_DIR = "work-method"
COPY_FILES = {"AGENTS.md": "AGENTS.md", "rules/git-workflow.md": "git-workflow.md"}
COPY_MARKER = "<!-- 원본: "
PLUGIN_URL = "https://gitlab.am.micube.dev/project-plugin/project/-/"
LINK = re.compile(r"(\]\()([^)\s]+)(\))")
PERSONAL_FILES = ("user.toml", "models.toml")
HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.+?)[ \t]*#*[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


class StartError(ValueError):
    """An input error whose diagnostic contains no input file contents."""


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


def plugin_root() -> Path:
    """#69: the Plugin is the clone this tool lives in, wherever it is (inside the workspace or not)."""
    if git is None or not (PLUGIN / "harness/install.py").is_file() or not (PLUGIN / "STRUCTURE.md").is_file():
        raise StartError("Plugin 폴더 아님: Plugin clone의 tools/init/init.py를 부름")
    # A tool cache copy is not a git clone; hooks pointing there would break on the next plugin update.
    if not is_git_repo(PLUGIN):
        raise StartError("Plugin이 git clone 아님: 툴 캐시 사본이 아니라 Plugin clone의 도구를 부름")
    return PLUGIN


def default_report(answers: Path) -> Path:
    """--report를 생략하면 답 파일 옆의 새 이름(F-PL-26 project-start QA의 `answer26`). 있는 파일은 덮지 않는다."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    return answers.absolute().parent / f"{answers.stem}.report-{stamp}-{secrets.token_hex(2)}.txt"


def report_path(requested: Path | None, workspace: Path, answers: Path) -> Path:
    requested = default_report(answers) if requested is None else requested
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
    docs: Path, repos: list[Path], plugin: Path, settings: dict, report: list[str], held: dict | None = None,
) -> dict[Path, list[str]]:
    """견본 문서를 쓴다. `held`(보류한 저장소)에는 아무 파일도 쓰지 않는다(F-PL-24 project-start)."""
    held = held or {}
    sitemap = sitemap_path(docs, settings)
    inside = sitemap.resolve().is_relative_to(docs.resolve())
    sitemap_relative = os.path.relpath(sitemap, docs)
    use_sitemap = inside or sitemap.is_file()
    if not inside:
        report.append("사람 몫 작업 지도 없음: [docs] sitemap" if not use_sitemap else "사람 몫 작업 지도 관리: [docs] sitemap")
    replacements = {
        "docs": docs.name,
        "sitemap_import": f"@{sitemap_relative}\n" if use_sitemap else "",
        "sitemap_link": f"\n작업은 [작업 지도]({markdown_link(sitemap_relative)})에서 찾는다.\n" if use_sitemap else "",
    }
    created = {docs: []}
    for name in DOC_FILES if docs not in held else ():
        if name == SITEMAP_FILE and not inside:
            continue
        output = sitemap_relative if name == SITEMAP_FILE else name
        save_document(docs, "docs", name, output, replacements, report, created[docs])
    for repo in implementation_repos(repos, docs, plugin):
        if repo in held:
            continue
        created[repo] = []
        for name in REPO_FILES:
            save_document(repo, "repo", name, name, replacements, report, created[repo])
    return created


def save_document(
    repo: Path, folder: str, name: str, output: str, replacements: dict, report: list[str], created: list[str],
) -> None:
    values = replacements
    if name != "CLAUDE.md":
        values = dict(replacements, docs=markdown_link(replacements["docs"]))
    text = template(f"{folder}/{name}").format_map(values)
    save_file(repo, repo / output, text, f"{repo.name}/{output}", report, compare=True)
    if same_as_template(report, f"{repo.name}/{output}"):
        created.append(output)


def same_as_template(report: list[str], display: str) -> bool:
    return report[-1] in (f"만듦 {display}", f"건너뜀 {display}")


def plugin_source(plugin: Path) -> tuple[str, str]:
    """(manifest name, "<version> @ <HEAD 12>") of the Plugin; the folder name or path is never used (#69)."""
    try:
        manifest = json.loads((plugin / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        manifest = {}
    manifest = manifest if isinstance(manifest, dict) else {}
    name, version = manifest.get("name"), manifest.get("version")
    head = git(plugin, "rev-parse", "--short=12", "HEAD").stdout.strip()
    return (name if isinstance(name, str) and name.isprintable() else "project",
            f"{version if isinstance(version, str) else '판 미확인'} @ {head or '미확인'}")


def copy_link(source: str, target: str, plugin: Path) -> str:
    """A link of the plugin file `source` as seen from the copy: copied files stay local, the rest go to the plugin URL."""
    if target.startswith("#") or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", target):
        return target
    path, mark, anchor = target.partition("#")
    # 원본과 대상은 Markdown 경로다. Windows에서도 복사 대상 키와 GitLab URL은 /를 쓴다.
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source), path))
    if resolved.startswith(".."):
        return target
    if resolved in COPY_FILES:
        return COPY_FILES[resolved] + mark + anchor
    kind = "tree" if path.endswith("/") or (plugin / resolved).is_dir() else "blob"
    return f"{PLUGIN_URL}{kind}/dev/{resolved}{'/' if path.endswith('/') else ''}{mark}{anchor}"


def copy_body(source: str, plugin: Path) -> str:
    output, fence = [], ""
    for line in (plugin / source).read_text(encoding="utf-8").splitlines(keepends=True):
        delimiter = FENCE.match(line)
        if delimiter:
            marker, tail = delimiter.groups()
            if not fence:
                fence = marker
            elif marker.startswith(fence) and not tail.strip():
                fence = ""
        elif not fence:
            line = LINK.sub(lambda match: match[1] + copy_link(source, match[2], plugin) + match[3], line)
        output.append(line)
    return "".join(output)


def write_copies(docs: Path, plugin: Path, update: bool, report: list[str], created: list[str]) -> None:
    """#69: the work-method copy in the document repository, compared without its source line and replaced on request."""
    name_of_plugin, version = plugin_source(plugin)
    for source, name in COPY_FILES.items():
        body = copy_body(source, plugin)
        marker = f"{COPY_MARKER}{name_of_plugin}/{source} ({version}). 고치지 않는다. 갱신은 /project:init -->\n"
        output = f"{COPY_DIR}/{name}"
        display = f"{docs.name}/{output}"
        path = docs / output
        changed = existing_difference(path, body)
        if changed is None:
            save_file(docs, path, marker + body, display, report)
        elif changed and update:
            replace_copy(docs, path, marker + body, display, report)
        else:
            report.append(f"다름 {display} {changed}" if changed else f"건너뜀 {display}")
        if same_as_template(report, display):
            created.append(output)


def replace_copy(root: Path, path: Path, text: str, display: str, report: list[str]) -> None:
    try:
        parent = path.parent.resolve()
        if path.is_file() and not path.is_symlink() and parent.is_relative_to(root.resolve()):
            path.write_text(text, encoding="utf-8", newline="")
            report.append(f"갱신 {display}")
            return
    except OSError:
        pass
    report.append(f"실패 {display}")


def existing_difference(path: Path, body: str) -> str | None:
    """None when there is no regular file, "" when it equals `body` ignoring its source marker line, else the 다름 note."""
    if not path.is_file() or path.is_symlink():
        return None
    try:
        existing = path.read_bytes().decode("utf-8")
        return difference(body, existing.partition("\n")[2] if existing.startswith(COPY_MARKER) else existing) or ""
    except UnicodeError:
        return "(견본 절: 읽을 수 없음; 견본에 없는 절 0개)"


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


def write_targets(repos: list[Path], plugin: Path) -> list[Path]:
    """3.3: the repositories init writes to; never the Plugin repository."""
    return [repo for repo in repos if repo.resolve() != plugin.resolve()]


def implementation_repos(repos: list[Path], docs: Path, plugin: Path) -> list[Path]:
    excluded = {docs.resolve(), plugin.resolve()}
    return [repo for repo in repos if repo.resolve() not in excluded]


def connect_hooks(plugin: Path, config: Path, repos: list[Path], report: list[str], held: dict | None = None) -> None:
    """install.py를 한 번 부르고 git 설정을 다시 읽는다. 보류한 저장소는 설치 대상에서 뺀다."""
    held = held or {}
    ready = [repo for repo in repos if repo not in held]
    for repo, reasons in held.items():
        report.append(guard.hold_report(repo.name, reasons))
    if not ready or not config.is_file():
        if ready:
            report.append("사람 몫 훅 연결: project.toml을 만든 뒤 다시 부름")
        return
    # 보류가 없으면 종전과 같은 인자로 부른다. 보류가 있으면 나머지 이름만 넘겨 보류 저장소는 건드리지 않는다.
    only = [arg for repo in ready for arg in ("--only", repo.name)] if held else []
    install = command(sys.executable, str(plugin / "harness/install.py"), str(config), *only)
    lines = install.stdout.splitlines()
    install_held = {line.split(" ", 2)[1] for line in lines if line.startswith("보류: ")}
    if install.returncode and (not install_held or any(line.startswith(("실패", "설정 오류")) for line in lines)):
        report.append(f"실패 install.py exit {install.returncode}")
    # 선택 저장소 활성화 전 안내(등록 경로 밖 worktree 거절, F-PL-24 project-start 4절)를 보고에도 옮긴다.
    report.extend(line for line in lines if line.startswith("안내: "))
    for repo in ready:
        if repo.name in install_held:
            line = next(line for line in lines if line.startswith(f"보류: {repo.name} "))
            report.append(f"사람 몫 {repo.name}: 보류 {line.removeprefix('보류: ' + repo.name + ' ')} — {guard.hook_guard.RECOVERY}")
        else:
            report.append(f"{'연결' if hooks_connected(repo, plugin, config) else '실패'} {repo.name}")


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
    parser = argparse.ArgumentParser(description=(
        "답 파일로 새 과제를 셋팅하거나(--approve로 원격까지) 셋팅을 검사한다(--check). "
        "쓰기 전 진단은 --diagnose, 사용자가 고른 기존 원격 한 건의 복제는 --clone."))
    for param in ("workspace", "answers"):
        parser.add_argument(f"--{param}", type=Path)
    parser.add_argument("--report", type=Path, help=(
        "새 보고 파일 경로. 생략하면 답 파일 옆 <답 파일 이름>.report-<시각>-<난수>.txt를 새로 만듦. "
        "있는 파일·workspace·개인 설정·Plugin 안은 거절하고, 보고 쓰기는 이 파일 하나뿐"))
    parser.add_argument("--approve")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--update-copy", action="store_true", help=f"견본과 다른 {COPY_DIR}/ 사본을 지금 Plugin 판으로 바꿈")
    parser.add_argument("--diagnose", action="store_true", help="읽기만 하는 진단 (원격·호스트 조회 없음)")
    parser.add_argument("--clone", metavar="NAME", help="답 파일 [clone]의 한 이름만 복제")
    parser.add_argument("--clone-url", metavar="URL", help="진단 화면에서 확인한 그 이름의 주소 (--clone과 함께)")
    args = parser.parse_args()
    problem = mode_problem(args)
    if problem:
        parser.error(problem)
    return args


def mode_problem(args: argparse.Namespace) -> str | None:
    """실행 모드 조합 오류(F-PL-26 project-start 2절). --diagnose·--clone·--check는 서로 배타적이다."""
    modes = [flag for flag, on in (("--diagnose", args.diagnose), ("--clone", args.clone is not None), ("--check", args.check)) if on]
    writes = [flag for flag, on in (("--approve", args.approve is not None), ("--report", args.report is not None),
                                    ("--update-copy", args.update_copy)) if on]
    if args.workspace is None:
        return "--workspace가 필요함"
    if len(modes) > 1:
        return f"함께 쓸 수 없음: {', '.join(modes)}"
    if args.clone_url is not None and args.clone is None:
        return "--clone-url은 --clone과 함께만"
    if modes and modes[0] in ("--diagnose", "--clone") and writes:
        return f"{modes[0]}는 쓰기 인자와 함께 쓸 수 없음: {', '.join(writes)}"
    if modes == ["--clone"] and (args.answers is None or args.clone_url is None):
        return "--clone에는 --answers와 --clone-url이 필요함"
    if not modes and args.answers is None:
        return "--workspace와 (--check·--diagnose 또는 --answers)가 필요함"
    return None


def protected_branches(settings: dict) -> list[str]:
    value = settings_table(settings, "git").get("protected_branches")
    if value is None:
        value = tomllib.loads(template("project.toml"))["git"]["protected_branches"]
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise StartError("설정 형식 오류: git.protected_branches")
    if "dev" not in value:
        raise StartError("protected_branches에 dev 없음")
    return value


def docs_allowed(docs: Path, settings: dict) -> set[str]:
    allowed = {"project.toml", "AGENTS.md", "CLAUDE.md", SITEMAP_FILE, "README.md", ".gitignore", ".gitattributes",
               ".gitlab", ".github", ".gitlab-ci.yml", COPY_DIR, *(name.split("/")[0] for name in DOC_FILES)}
    for value in settings_table(settings, "docs").values():
        if isinstance(value, str) and value:
            allowed.add(value.removeprefix(f"{docs.name}/").split("/")[0])
    prefix = f"{docs.name}/"
    for name, table in settings.items():
        if name != "docs" and isinstance(table, dict):
            for value in table.values():
                if isinstance(value, str) and value.startswith(prefix) and len(value) > len(prefix):
                    allowed.add(value.removeprefix(prefix).split("/")[0])
    return allowed


def implementation_items(docs: Path, settings: dict) -> list[str]:
    """Top-level tracked items of the document repository outside the allowed set (3.2)."""
    if git(docs, "rev-parse", "--verify", "-q", "HEAD").returncode:
        return []
    tracked = git(docs, "ls-files", "-z").stdout.split("\0")
    return sorted({path.split("/")[0] for path in tracked if path} - docs_allowed(docs, settings))


def check_document_repo(docs: Path, settings: dict) -> None:
    items = implementation_items(docs, settings)
    if items:
        more = f" 외 {len(items) - 5}개" if len(items) > 5 else ""
        raise StartError(f"문서 저장소에 구현 파일: {', '.join(items[:5])}{more}")


def detect_host(docs: Path, settings: dict) -> tuple[str, bool]:
    """(host, whether the document repository has an origin). A different origin host stops the start."""
    configured = settings["git"]["host"].lower()
    url = origin_url(docs)
    remote = split_remote(url) if url else None
    if remote is None:
        return configured, False
    if remote[0] != configured:
        raise StartError(f"호스트 다름: 설정 {settings['git']['host']}, origin {remote[0]}")
    return remote[0], True


def load_settings(answers: dict, docs: Path) -> tuple[dict, str]:
    config = docs / "project.toml"
    if config.exists() or config.is_symlink():
        return load_toml(config, "project.toml"), ""
    project_text = create_project(answers, docs.name)
    return tomllib.loads(project_text), project_text


def prepare(args: argparse.Namespace) -> dict:
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        raise StartError("workspace 폴더 없음")
    path = report_path(args.report, workspace, args.answers)
    answers = load_toml(args.answers, "답 파일")
    plugin = plugin_root()
    docs = document_repo(workspace, answers, plugin)
    settings, project_text = load_settings(answers, docs)
    names = validate_settings(settings)
    if docs.name not in names:
        raise StartError("문서 저장소가 repos에 없음")
    if not is_git_repo(docs):
        raise StartError("문서 저장소가 git 아님")
    validate_paths(workspace, docs, plugin, docs / "project.toml", names, settings)
    if not (PERSONAL / "user.toml").exists() and "assignee" in answers and not isinstance(answers["assignee"], str):
        raise StartError("답 형식 오류: assignee")
    protected = protected_branches(settings)
    host, has_origin = detect_host(docs, settings)
    check_document_repo(docs, settings)
    selection_or_error(settings)
    return {
        "report": path, "workspace": workspace, "plugin": plugin, "docs": docs, "answers": answers, "names": names,
        "settings": settings, "project_text": project_text, "protected": protected, "host": host, "origin": has_origin,
    }


def validate_paths(workspace: Path, docs: Path, plugin: Path, config: Path, names: list[str], settings: dict) -> None:
    if config.resolve().parent != docs.resolve():
        raise StartError("project.toml 경로 오류")
    for name in names:
        path = (workspace / name).resolve()
        if not path.is_relative_to(workspace) and path != plugin.resolve():
            raise StartError("설정 경로 오류: workspace.repos")
    fixed_paths = [config, *(docs / name for name in DOC_FILES if name != SITEMAP_FILE),
                   *(docs / COPY_DIR / name for name in COPY_FILES.values())]
    destination = sitemap_path(docs, settings).resolve()
    root = docs.resolve()
    if destination in {root, *(path.resolve() for path in fixed_paths)}:
        raise StartError("설정 경로 겹침: docs.sitemap")
    if destination.is_relative_to(root) and ".git" in destination.relative_to(root).parts:
        raise StartError("설정 경로 오류: docs.sitemap")


def remote_setup(args: argparse.Namespace, run: dict, targets: list[Path], candidates: dict, report: list[str]) -> None:
    """3.3~3.6: plan the remote writes and, when approved, write them."""
    if not run["origin"]:
        for repo in targets:
            if not origin_url(repo):
                report.append(f"사람 몫 {repo.name}: origin 없음")
            head = git(repo, "rev-parse", "--verify", "-q", "HEAD").returncode == 0
            stages = [stage for stage, *_ in STAGES if not (head and stage == "첫 커밋")]
            report.append(f"사람 몫 {repo.name}: {', '.join(stages)}")
        return
    host = adapter_for(run["host"])
    if not host.authenticated():
        report.extend((f"{host.name} 조회 미확인 ({host.cli} 인증 없음)", f"사람 몫 {host.cli} 인증 뒤 다시 부름"))
        return
    group = run["settings"]["git"]["group"]
    if not host.group_ready(group, report):
        return
    account = host.account()
    if account is None:
        report.append(f"실패 {host.name} 계정 조회")
        return
    repos = []
    for repo in targets:
        url = origin_url(repo)
        remote = split_remote(url) if url else None
        if remote is None:
            report.append(f"사람 몫 {repo.name}: origin 없음")
        else:
            repos.append(Repo(repo.name, repo, remote[1], candidates.get(repo, [])))
    context = Context(host, account, group, run["protected"], TEMPLATES / "repo/forms", report)
    plan(context, repos, args.approve)


def selection_or_error(settings: dict) -> list[str]:
    try:
        return guard.push_policy.selection(settings)
    except guard.push_policy.PolicyError as exc:
        raise StartError(exc.reason) from None


def holds(run: dict) -> dict[Path, list[str]]:
    """쓰기 전에 정하는 보류(F-PL-24 project-start): 기존 훅 충돌, 원격 준비가 안 된 선택 저장소.

    충돌과 원격 준비 미완료는 파일 생성보다 먼저 판단한다. 보류한 저장소에는 파일·훅·원격 쓰기를 하지 않는다.
    """
    workspace, docs, plugin, settings = run["workspace"], run["docs"], run["plugin"], run["settings"]
    repos = [workspace / name for name in run["names"] if is_git_repo(workspace / name)]
    held = guard.conflict_holds(repos, plugin, docs / "project.toml")
    expected = {repo: expected_files(docs, repo, settings) for repo in repos if repo.resolve() != plugin.resolve()}
    for repo, reasons in guard.selected_holds(run, [r for r in repos if r not in held], expected).items():
        held[repo] = reasons
    return held


def initialize(args: argparse.Namespace, run: dict, report: list[str]) -> None:
    docs, plugin, settings, project_text = run["docs"], run["plugin"], run["settings"], run["project_text"]
    config = docs / "project.toml"
    held = holds(run)
    if docs not in held:
        save_file(docs, config, project_text, f"{docs.name}/project.toml", report)
    config_created = report[-1:] == [f"만듦 {docs.name}/project.toml"]
    # 새 설정으로 계획했는데 파일을 만들지 못했다면 멈춘다. 다른 설정을 가리키는 훅이 설치될 수 있다.
    if project_text and not config_created and docs not in held:
        report.append("실패 새 project.toml 확인")
        return
    config_kept = config_created or report[-1:] == [f"건너뜀 {docs.name}/project.toml"]
    repos = git_repos(run["workspace"], run["names"], report)
    # 플러그인 복제본은 훅을 제공한다. 과제의 원격 저장소에 반영할 파일을 고를 때는 제외한다.
    targets = [repo for repo in write_targets(repos, plugin) if repo not in held]
    candidates = write_documents(docs, repos, plugin, settings, report, held)
    if docs not in held:
        write_copies(docs, plugin, args.update_copy, report, candidates[docs])
    if config_kept:
        candidates[docs].insert(0, "project.toml")
    write_personal(run["answers"], report)
    connect_hooks(plugin, config, repos, report, held)
    remote_setup(args, run, targets, candidates, report)
    handoff(docs, plugin, repos, settings, report)


def find_config(workspace: Path) -> Path:
    found = []
    for folder in sorted(workspace.iterdir()):
        config = folder / "project.toml"
        try:
            repos = settings_table(load_toml(config, "project.toml"), "workspace").get("repos", []) if config.is_file() else []
        except StartError:
            continue
        if isinstance(repos, list) and folder.name in repos:
            found.append(config)
    if len(found) != 1:
        raise StartError("과제 설정 없음" if not found else f"과제 설정 {len(found)}개")
    return found[0]


def expected_files(docs: Path, repo: Path, settings: dict) -> list[str]:
    if repo != docs:
        return list(REPO_FILES)
    sitemap = sitemap_path(docs, settings)
    names = ["project.toml", *(name for name in DOC_FILES if name != SITEMAP_FILE)]
    if sitemap.resolve().is_relative_to(docs.resolve()):
        names.insert(3, Path(os.path.relpath(sitemap, docs)).as_posix())
    return [*names, *(f"{COPY_DIR}/{name}" for name in COPY_FILES.values())]


def setup_check(args: argparse.Namespace) -> int:
    """3.8: exit 0 셋팅 됨, 3 셋팅 안 됨, 2 시작 못 함."""
    workspace = args.workspace.resolve()
    writes = [f"--{name}" for name in ("answers", "report", "approve") if getattr(args, name) is not None]
    writes += ["--update-copy"] if args.update_copy else []
    if writes:
        raise StartError(f"--check는 쓰기 인자와 함께 쓸 수 없음: {', '.join(writes)}")
    if not workspace.is_dir():
        raise StartError("workspace 폴더 없음")
    config = find_config(workspace)
    docs = config.parent
    settings = load_toml(config, "project.toml")
    names = validate_settings(settings)
    selected = selection_or_error(settings)
    host, _ = detect_host(docs, settings)
    targets, lines, guarded = {}, [], []
    for name in names:
        repo = workspace / name
        if repo.resolve() == PLUGIN:
            # 등록한 플러그인 자체: 안내 파일·원격은 보지 않지만 기존 훅 충돌은 본다(F-PL-24 project-start).
            guarded += [repo] if is_git_repo(repo) else []
            continue
        if not is_git_repo(repo):
            lines.append(f"셋팅 안 됨 {name}: 폴더 없음")
            continue
        targets[repo] = expected_files(docs, repo, settings)
        guarded.append(repo)
    lines += check(not implementation_items(docs, settings), docs, targets, PLUGIN, config, host, (guarded, selected))
    if lines != ["셋팅 됨"] and "셋팅 됨" in lines:
        lines.remove("셋팅 됨")
    sys.stdout.write("".join(f"{line}\n" for line in lines))
    return 0 if lines == ["셋팅 됨"] else 3


class Report(list):
    """Report lines, each appended to the report file as soon as it exists (3.4)."""

    def __init__(self, target):
        super().__init__()
        self.target = target

    def append(self, line: str) -> None:
        super().append(line)
        self.target.write(f"{line}\n")
        self.target.flush()

    def extend(self, lines) -> None:
        for line in lines:
            self.append(line)


def start(args: argparse.Namespace) -> tuple[dict, object]:
    run = prepare(args)
    return run, run["report"].open("x", encoding="utf-8", newline="")


def main() -> int:
    args = parse_args()
    try:
        if args.check:
            return setup_check(args)
        if args.diagnose or args.clone is not None:
            plugin_root()
            return (diagnose if args.diagnose else clone).run(args, sys.modules[__name__])
        run, target = start(args)
    except StartError as exc:
        print(str(exc))
        return 2
    except FileExistsError:
        print("보고 파일 있음")
        return 2
    except (OSError, ValueError, RuntimeError):
        print("시작 경로 또는 설정을 읽을 수 없음")
        return 2
    with target:
        report = Report(target)
        try:
            initialize(args, run, report)
        except (OSError, ValueError, RuntimeError):
            report.append("실패 파일 처리")
    sys.stdout.write("".join(f"{line}\n" for line in report))
    return int(any(line.startswith("실패 ") or line == "승인과 다름" for line in report))


if __name__ == "__main__":
    sys.exit(main())
