"""새 과제의 Obsidian 보관함을 미리 본다. --apply일 때만 빈 위키에 견본을 만든다."""

from datetime import date
import argparse
from pathlib import Path
import sys
import tomllib

sys.dont_write_bytecode = True
from local import data_rules, plain, protected

TEMPLATES = Path(__file__).resolve().parents[2] / "templates/ontology"
NOTES = {
    "home": "업무 지도",
    "code": "코드 지도",
    "decision": "승인 범위",
    "qa": "화면 검증",
    "retro": "회고",
}


def check_path(path):
    # Windows의 junction도 위키 밖으로 쓰기를 돌릴 수 있다. 끊긴 링크 역시 빈 경로가 아니다.
    try:
        safe = plain(path)
    except FileNotFoundError:
        return
    if not safe:
        raise ValueError(f"링크 경로 보류: {path.name}")


def project(config):
    config = config.absolute()
    root = config.parent
    check_path(root)
    check_path(config)
    if config.name != "project.toml" or not config.is_file():
        raise ValueError("문서 저장소의 project.toml 필요")
    cfg = tomllib.loads(config.read_text(encoding="utf-8-sig"))
    repos = cfg["workspace"]["repos"]
    settings = cfg.get("git", {})
    if not isinstance(settings, dict):
        raise ValueError("git 설정 표 확인 필요")
    # init이 확인한 문서 저장소만 대상으로 한다. 구현 폴더의 설정 사본은 거절한다.
    if not settings.get("ledger_repo"):
        raise ValueError("git.ledger_repo 설정 필요")
    ledger = settings["ledger_repo"]
    if not isinstance(repos, list) or root.name not in repos or ledger != root.name:
        raise ValueError("등록한 문서 저장소에서 실행하세요")
    globs, _ = data_rules(cfg)
    if globs is None:
        raise ValueError("보호 경로 설정 확인 필요")
    return root, globs


def plan(root, globs):
    folder = root / "wiki"
    settings = root / ".obsidian"
    check_path(folder)
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        print("보존: 기존 wiki가 있어 노트와 그래프를 변경하지 않음")
        return {}
    check_path(settings)
    if settings.exists() and not settings.is_dir():
        raise ValueError(".obsidian 폴더 확인 필요")
    graph = settings / "graph.json"
    check_path(graph)
    files = {folder / f"{name}.md": TEMPLATES / f"{key}.md" for key, name in NOTES.items()}
    # 보호 대상 하나만 빠져도 사용자가 승인한 생성 목록과 다르므로 쓰기 전에 전체를 보류한다.
    if protected(".obsidian/graph.json", globs):
        raise ValueError("그래프 경로가 보호 대상입니다")
    if graph.exists() and not graph.is_file():
        raise ValueError("그래프 설정 파일 확인 필요")
    if graph.exists():
        print("보존: 기존 설정 .obsidian/graph.json")
    else:
        files[graph] = TEMPLATES / "graph.json"
    if any(protected(p.relative_to(root).as_posix(), globs) for p in files):
        raise ValueError("위키 경로가 보호 대상입니다")
    # 견본이 누락됐을 때 일부만 생성되는 일을 막는다. 날짜는 처음 만든 날로 고정한다.
    today = date.today().isoformat()
    return {p: src.read_text(encoding="utf8").replace("{{date}}", today) for p, src in files.items()}


def start(config, apply=False):
    root, globs = project(config)
    files = plan(root, globs)
    for path, content in files.items():
        if apply:
            path.parent.mkdir(exist_ok=True)
            check_path(path.parent)
            # 미리보기 후 사용자가 만든 파일도 교체하지 않는다.
            with path.open("x", encoding="utf8", newline="\n") as out:
                out.write(content)
        print("만듦" if apply else "예정", path.relative_to(root).as_posix())
    if files:
        print("보관함:", root)
        print("첫 노트: wiki/업무 지도.md")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--apply", action="store_true", help="표준 템플릿을 새 파일로 생성")
    args = parser.parse_args()
    try:
        start(args.config, args.apply)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print("보류:", error, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())