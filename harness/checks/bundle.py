"""격리 호출 자료 묶음 만들기 (F-PL-03 9.2, 10.3). 표준 라이브러리만 쓴다.

마스터가 손으로 돌린다(git hook·CI 아님). 묶음에 무엇을 넣을지는 정하지 않고(`council/isolation.md` 표가 원본, 마스터가 고름)
복사, 글자 수, 위쪽 지시 파일만 본다.

    python <project>/harness/checks/bundle.py --out <새 폴더> \\
        [--rule <파일>[#<제목 글자>]]... [--file <파일>]... [--asset <PNG 파일>]... [--limit-approved "<사용자 문구>"]

- `--rule`: 규칙 사본(`rules/`·`council/`·`milestone/`에서 복사한 것, `git archive`로 푼 판정 head 파일 포함). `#<제목 글자>`가 있으면
  그 글자로 끝나는 제목 줄부터 같은 수준 이상의 다음 제목 전까지만 복사한다. `--file`: 그 밖 자료.
  비UTF-8 자료는 바이트 그대로 복사하고 크기를 바이트로 기록한다.
- `--asset`: 이미지 자산(`.png`만). 바이트 그대로 복사하고 글자 수를 세지 않으며 규칙 사본 합에도 넣지 않는다.
  `copies.txt` 크기 칸은 바이트, 분류 칸은 `자산`. 상한 40장·합 20,971,520바이트(넘으면 1). 원본 경로가 과제 설정
  `[data] protected_globs`에 걸리면(맞추기 함수는 `pre_commit.py`의 것, `allow_globs` 예외는 쓰지 않음) 복사하지 않고 2. 과제 설정이나 그 키가 없으면 보호 여부를 모르므로 `--asset`이 있을 때만 2.
- exit 0 = 만듦, 1 = 입력은 읽었고 조건이 안 맞음(위쪽 지시 파일, 빈 규칙 사본, 상한), 2 = 입력을 읽을 수 없거나 형식이 틀림.
  1·2면 만든 폴더를 지운다(반쯤 찬 묶음을 쓰지 않음). 형식 오류와 조건 어긋남이 같이 있으면 2다.
- 글자 수는 `wc -m`과 같게 UTF-8 글자로 센다. 규칙 사본 합이 12,000자를 넘으면 `--limit-approved`(사용자 문구)가 있어야 한다.
- 빈 규칙 사본: 통째 파일이든 절이든 본문이 공백뿐이면(절은 제목 줄을 뺀 아래가 공백뿐이면) 빈 사본이다.
- stdout에는 실행마다 달라지는 값(`--out`, 입력 경로)을 넣지 않는다. 그 값은 stderr로 찍는다. 예외: 위쪽 지시 파일, 이름 겹침,
  빈 사본 메시지는 어느 파일인지 알려야 하므로 그 경로를 stdout에 찍는다(F-PL-03-AC39).
"""

from __future__ import annotations

import argparse
import shutil
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path

import _config

PREFIX = "[bundle]"
LIMIT = f"{PREFIX} 이 스크립트는 복사·글자 수·위쪽 지시 파일만 본다. 무엇을 넣었는지 맞는지는 보지 않는다."
# CP-4: 격리 호출 규칙 사본 상한(isolation.md 절차 2). 바꾸면 isolation.md와 함께 고친다.
# CP-6: stage_read.py가 역할 컨텍스트(역할 파일 + 함께 읽음) 상한으로도 쓴다(milestone/README.md 분량 예산).
RULE_LIMIT = 12000
# 툴 지시 파일 이름(isolation.md 절차 1). 툴 표 "지시 파일 이름" 칸이 늘면 여기도 늘린다.
INSTRUCTION_NAMES = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md", ".agents", ".claude")
RULE_DIRS = ("rules", "council", "milestone")
RULE, MATERIAL, ASSET = "규칙 사본", "자료", "자산"
BINARY_MATERIAL = "파일(UTF-8 아님)"
# 이미지 자산(F-PL-03 10.3): 확장자와 상한. 상한은 작성자가 데이터 없이 정한 값이다.
ASSET_SUFFIX = ".png"
ASSET_COUNT_LIMIT = 40
ASSET_BYTES_LIMIT = 20 * 1024 * 1024


@dataclass
class Item:
    name: str  # 묶음 안 이름
    origin: str  # 원본 경로(절이면 `#<제목 글자>`가 붙음)
    data: bytes
    chars: int  # 자산과 비UTF-8 자료는 바이트 수
    kind: str  # RULE / MATERIAL / BINARY_MATERIAL / ASSET
    empty: bool = False


class Problems:
    """code 1 = 조건 어긋남, 2 = 입력 오류(형식)."""

    def __init__(self) -> None:
        self.items: list[tuple[int, str]] = []

    def add(self, code: int, text: str) -> None:
        self.items.append((code, text))

    @property
    def code(self) -> int:
        return max((c for c, _ in self.items), default=0)


# ---------------------------------------------------------------- 1 폴더, 2 위쪽 지시 파일

def workspace_root() -> Path | None:
    config = _config.config_path()
    return config.resolve().parent.parent if config else None


def check_out(raw: str, problems: Problems) -> Path | None:
    """`--out`의 실제 경로(링크 풂): 없거나 빈 폴더, 저장소와 workspace 밖. 어긋나면 None."""
    out = Path(raw).resolve()
    ok = True
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        problems.add(2, f"--out은 없거나 빈 폴더여야 합니다 (이미 있고 비어 있지 않음: {out.name})")
        ok = False
    workspace = workspace_root()
    if workspace is None:
        print(f"{PREFIX} {_config.missing_message()}", file=sys.stderr)
        problems.add(2, "과제 설정(project.toml)을 찾지 못해 workspace 위치를 알 수 없습니다")
        ok = False
    for label, base in (("저장소", _config.repo_root().resolve()), ("workspace", workspace)):
        if base is not None and out.is_relative_to(base):
            problems.add(2, f"--out이 {label} 안입니다. 밖에 만듭니다")
            ok = False
    return out if ok else None


def check_upward(out: Path, problems: Problems) -> None:
    for folder in (out, *out.parents):
        for name in INSTRUCTION_NAMES:
            if (folder / name).exists():
                problems.add(1, f"위쪽에 툴 지시 파일이 있습니다: {folder / name}")


# ---------------------------------------------------------------- 3 복사 자료 읽기, 4 분류

def heading_level(line: str) -> int:
    stripped = line.lstrip(" ")
    hashes = len(stripped) - len(stripped.lstrip("#"))
    if 1 <= hashes <= 6 and len(line) - len(stripped) <= 3 and stripped[hashes:hashes + 1] in (" ", "\t"):
        return hashes
    return 0


def headings(lines: list[str]) -> list[tuple[int, int]]:
    """(줄 번호, 수준). 울타리 코드 블록 안은 보지 않는다."""
    found, fence = [], False
    for number, line in enumerate(lines):
        if line.lstrip(" ").startswith(("```", "~~~")):
            fence = not fence
        elif not fence and heading_level(line):
            found.append((number, heading_level(line)))
    return found


def cut_section(text: str, wanted: str) -> tuple[str, bool] | None:
    """`wanted`로 끝나는 제목 줄부터 같은 수준 이상의 다음 제목 전까지. (잘라낸 글, 제목 아래가 비었나)."""
    lines = text.splitlines(keepends=True)
    marks = headings(lines)
    for index, (start, level) in enumerate(marks):
        if lines[start].rstrip().endswith(wanted):
            end = next((n for n, lv in marks[index + 1:] if lv <= level), len(lines))
            return "".join(lines[start:end]), not "".join(lines[start + 1:end]).strip()
    return None


def under_rule_dirs(path: Path) -> bool:
    root = _config.repo_root().resolve()
    return path.is_relative_to(root) and path.relative_to(root).parts[:1] in [(d,) for d in RULE_DIRS]


def bundle_name(path: Path) -> str:
    return path.name + ".copy" if path.name.casefold() in {n.casefold() for n in INSTRUCTION_NAMES} else path.name


def load_item(spec: str, kind: str, problems: Problems) -> Item | None:
    path_text, _, wanted = spec.partition("#") if kind == RULE else (spec, "", "")
    path = Path(path_text).resolve()
    if kind == MATERIAL and under_rule_dirs(path):
        problems.add(2, f"--file {path.name}은 규칙 사본입니다(rules/·council/·milestone/ 아래). --rule로 넘깁니다")
        return None
    try:
        data = path.read_bytes()
    except OSError:
        problems.add(2, f"파일을 읽을 수 없습니다: {path.name}")
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        if kind == MATERIAL:
            return Item(bundle_name(path), str(path), data, len(data), BINARY_MATERIAL)
        problems.add(2, f"UTF-8이 아닙니다: {path.name} (UTF-8로 저장하세요)")
        return None
    item = Item(bundle_name(path), str(path), data, len(text), kind, empty=(kind == RULE and not text.strip()))
    if wanted:
        cut = cut_section(text, wanted)
        if cut is None:
            problems.add(2, f"{path.name}에 `{wanted}`로 끝나는 제목이 없습니다")
            return None
        text, blank = cut
        item.data, item.chars, item.origin = text.encode("utf-8"), len(text), f"{path}#{wanted}"
        item.empty = item.empty or blank
    return item


# ---------------------------------------------------------------- 이미지 자산 (F-PL-03 10.3)

def _rules():
    import pre_commit  # 보호 데이터 규칙의 원본(설정 읽기·경로 맞추기). F-PL-03-AC26과 같이 함수 안에서 불러온다

    return pre_commit


def data_rules(problems: Problems) -> list[str] | None:
    """과제 설정의 protected_globs. 설정을 못 찾거나 읽지 못하거나 키가 없으면 None(보호 여부를 모름, exit 2).

    `allow_globs` 예외는 자산에 쓰지 않는다(F-PL-03 10.3).
    """
    path = _config.config_path()
    if path is None:
        # 찾아본 경로는 check_out()에서 stderr로 한 번 출력한다.
        problems.add(2, "보호 데이터 여부를 알 수 없어 --asset을 복사하지 않습니다")
        return None
    try:
        with path.open("rb") as f:
            globs = _rules().data_rules(tomllib.load(f))[0]
    except (OSError, tomllib.TOMLDecodeError) as exc:
        print(f"{PREFIX} {_config.read_error(path, exc)}", file=sys.stderr)
        problems.add(2, "과제 설정(project.toml)을 읽을 수 없어 보호 데이터 여부를 알 수 없습니다. --asset은 복사하지 않습니다")
        return None
    if globs is None:
        problems.add(2, "과제 설정에 `[data] protected_globs` 목록이 없어 보호 데이터 여부를 알 수 없습니다. "
                        f"--asset은 복사하지 않습니다 (설정 파일: {path.absolute()})")
        return None
    return globs


def protected_hit(spec: str, globs: list[str]) -> str | None:
    """원본 경로(적힌 경로와 링크 푼 경로)를 보호 데이터 규칙에 맞춘다. 저장소 밖 파일이라 뒤쪽 부분 경로를 모두 기준 경로로 본다."""
    lib = _rules()
    candidates = [c for path in (Path(spec).absolute(), Path(spec).resolve()) for c in lib.base_paths(path)]
    return lib.protected_rule(candidates, globs, [])  # 자산은 allow_globs 예외 없음


def load_asset(spec: str, globs: list[str], problems: Problems) -> Item | None:
    path = Path(spec).resolve()
    if path.suffix.lower() != ASSET_SUFFIX:
        problems.add(2, f"--asset은 {ASSET_SUFFIX}만 받습니다: {path.name}")
        return None
    hit = protected_hit(spec, globs)
    if hit:
        problems.add(2, f"--asset {path.name}은 보호 데이터입니다(규칙 `{hit}`). 복사하지 않습니다")
        return None
    try:
        data = path.read_bytes()
    except OSError:
        problems.add(2, f"파일을 읽을 수 없습니다: {path.name}")
        return None
    return Item(bundle_name(path), str(path), data, len(data), ASSET)


def load_assets(specs: list[str], globs: list[str] | None, problems: Problems) -> list[Item]:
    if not specs or globs is None:
        return []
    return [item for item in (load_asset(s, globs, problems) for s in specs) if item]


def check_assets(items: list[Item], problems: Problems) -> None:
    assets = [i for i in items if i.kind == ASSET]
    size = sum(i.chars for i in assets)
    if len(assets) > ASSET_COUNT_LIMIT:
        problems.add(1, f"자산 {len(assets)}장이 상한 {ASSET_COUNT_LIMIT}장을 넘습니다")
    if size > ASSET_BYTES_LIMIT:
        problems.add(1, f"자산 합 {size}바이트가 상한 {ASSET_BYTES_LIMIT}바이트를 넘습니다")


# ---------------------------------------------------------------- 5 빈 사본, 6 상한, 이름 겹침

def check_items(items: list[Item], approved: str | None, problems: Problems) -> int:
    seen: dict[str, str] = {}
    for item in items:
        key = item.name.casefold()
        if key in seen:
            problems.add(2, f"묶음 안 이름이 겹칩니다: {item.name} ({seen[key]}, {item.origin})")
        seen[key] = item.origin
        if item.empty:
            problems.add(1, f"빈 규칙 사본입니다: {item.name} ({item.origin}). 제목 수준이나 글자를 확인하세요")
    total = sum(i.chars for i in items if i.kind == RULE)
    if total > RULE_LIMIT and not approved:
        problems.add(1, f"규칙 사본 합 {total}자가 상한 {RULE_LIMIT}자를 넘습니다(사용자 승인 문구는 --limit-approved)")
    return total


# ---------------------------------------------------------------- 7 만들기

def write_bundle(out: Path, items: list[Item], total: int, approved: str | None) -> None:
    out.mkdir(parents=True, exist_ok=True)
    for item in items:
        (out / item.name).write_bytes(item.data)
    lines = [f"{i.name}\t{i.origin}\t{i.chars}\t{i.kind}" for i in items] + [f"규칙 사본 합 {total}자"]
    if approved:
        lines.append(f'상한 예외: "{approved}"')
    (out / "copies.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def clear(out: Path, existed: bool) -> None:
    """실패하면 만든 것을 지운다. 원래 있던 빈 폴더는 비우기만 한다."""
    if not out.exists():
        return
    if not existed:
        shutil.rmtree(out, ignore_errors=True)
        return
    for child in out.iterdir():
        if child.is_dir():
            shutil.rmtree(child, ignore_errors=True)
        else:
            child.unlink(missing_ok=True)


def build(args: argparse.Namespace, problems: Problems) -> tuple[list[Item], int]:
    globs = data_rules(problems) if args.asset else None  # 폴더 검사 전에 읽어, 설정이 없으면 자산 쪽 이유도 찍는다
    out = check_out(args.out, problems)
    if out is None:
        return [], 0
    check_upward(out, problems)
    specs = [(s, RULE) for s in args.rule] + [(s, MATERIAL) for s in args.file]
    items = [item for item in (load_item(s, k, problems) for s, k in specs) if item]
    items += load_assets(args.asset, globs, problems)
    total = check_items(items, args.limit_approved, problems)
    check_assets(items, problems)
    if problems.code == 0:
        # 쓰다가 실패하면 이번에 만든 파일을 정리한다. 사용자가 미리 만든 출력 폴더는 남겨야 한다.
        existed = out.exists()
        try:
            write_bundle(out, items, total, args.limit_approved)
        except OSError as exc:
            problems.add(2, f"묶음을 쓸 수 없습니다 ({type(exc).__name__})")
            clear(out, existed)
    return items, total


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # 인자 오류도 exit 2와 한계 문장으로 끝낸다
        print(f"{PREFIX} 입력 오류: {message}")
        print(f"{PREFIX} 결과: 입력 오류 1건")
        print(LIMIT)
        sys.exit(2)


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = _Parser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, help="새 폴더(없거나 빈 폴더). 저장소와 workspace 밖")
    parser.add_argument("--rule", action="append", default=[], metavar="파일[#제목 글자]", help="규칙 사본")
    parser.add_argument("--file", action="append", default=[], metavar="파일", help="자료")
    parser.add_argument("--asset", action="append", default=[], metavar="PNG 파일", help="이미지 자산(.png, 바이트 그대로)")
    parser.add_argument("--limit-approved", metavar="사용자 문구", help="규칙 사본 상한 예외 승인 문구")
    return parser.parse_args(argv)


def harness_version() -> str:
    import ac_ids  # F-PL-03-AC26: 최상위 import는 표준 라이브러리와 `_config`만

    return ac_ids.harness_version()


def result_line(problems: Problems, items: list[Item], total: int) -> str:
    if problems.code == 2:
        return f"{PREFIX} 결과: 입력 오류 {sum(c == 2 for c, _ in problems.items)}건"
    if problems.code == 1:
        return f"{PREFIX} 결과: 실패 {len(problems.items)}건"
    rules, assets = sum(i.kind == RULE for i in items), sum(i.kind == ASSET for i in items)
    counts = f"규칙 사본 {rules}개, 자료 {len(items) - rules - assets}개" + (f", 자산 {assets}개" if assets else "")
    return f"{PREFIX} 결과: 묶음 만듦 ({counts}, 규칙 사본 합 {total}자)"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    print(f"{PREFIX} out {args.out} / harness {harness_version()}", file=sys.stderr)
    problems = Problems()
    items, total = build(args, problems)
    for code, text in problems.items:
        print(f"{PREFIX} {'입력 오류' if code == 2 else '조건 어긋남'}: {text}")
    print(result_line(problems, items, total))
    print(LIMIT)
    return problems.code


if __name__ == "__main__":
    sys.exit(main())
