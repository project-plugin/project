"""읽는 컨텍스트마다 읽는 양과 빠진 것·안 쓰는 것·중복을 잰다 (F-PL-11 3.5). 표준 라이브러리만 쓴다.

마스터가 손으로 돌린다(git hook·CI 아님).

    python <project>/harness/checks/stage_read.py --root <project 폴더> [--limit-approved "<사용자 문구>"]

- 마스터 컨텍스트 = `milestone/README.md` + 단계 파일 표(`| 단계 | 파일 | 입구 |`)의 파일 + 그 머리 `함께 읽음:` 줄의 파일
  (`함께 읽음(<구간>):` 줄이면 줄마다 컨텍스트 하나) + `skills/<입구>/SKILL.md`. 역할 컨텍스트 = `harness/stage_read.toml`
  `[roles]`의 역할 파일 + 그 머리 `함께 읽음:`. 줄의 `조건부:` 뒤 파일은 원본으로 치지 않고 안 쓰는 것·중복·상한에는 넣는다.
- 빠진 것: 컨텍스트 개념(`.toml` `[contexts]`)의 원본(`STRUCTURE.md` 개념 표 `원본` 칸)이 목록(조건부 빼고)에 없음.
  안 쓰는 것: 목록 파일의 개념(`.toml` `[files]`)이 컨텍스트 개념과 겹치지 않음, `rules/`·`council/roles/` 파일에 개념이 없음.
  중복: 목록 안 두 파일에 공백을 정리해 40자 이상인 같은 줄(표 머리·구분 줄·링크만인 줄·`함께 읽음` 줄 제외).
  상한: 마스터와 늘 읽힘(`AGENTS.md` + 모든 `SKILL.md` `description`)은 README 분량 예산, 역할은 `bundle.RULE_LIMIT`.
- 글자 수는 `wc -m`과 같게 UTF-8 글자로 센다.
- exit 0 = 통과, 1 = 빠진 것·안 쓰는 것·중복·상한 초과(`예외 필요`. `--limit-approved`가 있으면 상한만 0으로 두고 문구를 찍음),
  2 = 표·`.toml`·분량 예산·개념 표·목록 파일을 읽을 수 없음.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import ac_ids
import bundle

PREFIX = "[stage-read]"
LIMIT = f"{PREFIX} 이 검사는 목록·개념 대조·글자 수만 본다. 규칙 문장이 맞는지, 실제로 그 파일만 읽었는지는 보지 않는다."
README = "milestone/README.md"
TOML = "harness/stage_read.toml"
STRUCTURE = "STRUCTURE.md"
AGENTS = "AGENTS.md"
# CP-6: 읽는 목록·상한을 읽는 자리. 상한 수치의 원본은 README 분량 예산 한 곳이고 여기는 찾는 글자만 둔다.
STAGE_HEADING, STAGE_COLUMNS = "## 단계 파일", ["단계", "파일", "입구"]
CONCEPT_HEADING, CONCEPT_COLUMNS = "## 개념 (L1)", ["ID", "원본"]
BUDGET_LINE = "**분량 예산**"
BUDGET = {
    "master": re.compile(r"마스터 컨텍스트 ([\d,]+)자"),
    "always": re.compile(r"늘 읽힘(?:\([^)]*\))? ([\d,]+)자"),
}
READ_WITH = re.compile(r"^함께 읽음(?:\((?P<part>[^)]+)\))?:(?P<rest>.*)$")
CONDITIONAL = "조건부:"
LINK = re.compile(r"\]\(([^)\s]+)\)")
CONCEPT_ID = re.compile(r"^K\d+$")
SOURCE = re.compile(r"`([^`]+)`")
DUP_MIN = 40
SEP_LINE = re.compile(r"^\|[\s:|-]+\|?$")
LINK_ONLY = re.compile(r"^(?:[-*] )?\[[^\]]*\]\([^)]*\)[.,]?$")
InputError = ac_ids.InputError


@dataclass
class Context:
    name: str  # 출력 이름 ("마스터 0", "역할 designer")
    key: str  # `.toml` [contexts] 키
    files: list[str]  # 원본으로 치는 목록 (project 폴더 기준)
    conditional: list[str]
    limit: int


@dataclass
class Inputs:
    root: Path
    contexts: dict[str, list[str]]
    roles: dict[str, str]
    files: dict[str, list[str]]
    sources: dict[str, str]  # 개념 → 원본 파일
    budget: dict[str, int]
    texts: dict[str, str | None] = field(default_factory=dict)

    def text(self, rel: str) -> str | None:
        if rel not in self.texts:
            path = self.root / rel
            self.texts[rel] = path.read_text(encoding="utf-8") if path.is_file() else None
        return self.texts[rel]


@dataclass
class Report:
    out: list[str] = field(default_factory=list)
    code: int = 0
    exceeded: int = 0

    def add(self, code: int, text: str) -> None:
        self.out.append(f"  - {text}")
        self.code = max(self.code, code)


# ---------------------------------------------------------------- 입력 읽기 (못 읽으면 exit 2)

def read_required(root: Path, rel: str) -> str:
    try:
        return (root / rel).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise InputError(f"{rel}을 읽을 수 없습니다 ({type(exc).__name__})") from exc


def concept_list(value: object, where: str) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(v, str) and CONCEPT_ID.match(v) for v in value):
        raise InputError(f"{TOML} {where}: 값은 개념 ID(`K<n>`) 목록입니다")
    return value


def load_toml(root: Path) -> tuple[dict[str, list[str]], dict[str, str], dict[str, list[str]]]:
    try:
        data = tomllib.loads(read_required(root, TOML))
    except tomllib.TOMLDecodeError as exc:
        raise InputError(f"{TOML} 형식이 틀렸습니다 ({exc})") from exc
    tables = [data.get(name) for name in ("contexts", "roles", "files")]
    if not all(isinstance(t, dict) for t in tables):
        raise InputError(f"{TOML}에 [contexts]·[roles]·[files] 표가 있어야 합니다")
    contexts = {k: concept_list(v, f"[contexts] {k}") for k, v in tables[0].items()}
    if not all(isinstance(v, str) for v in tables[1].values()):
        raise InputError(f"{TOML} [roles]: 값은 역할 파일 경로입니다")
    files = {k: concept_list(v, f"[files] {k}") for k, v in tables[2].items()}
    return contexts, tables[1], files


def read_budget(root: Path) -> dict[str, int]:
    lines = [line for line in read_required(root, README).split("\n") if line.startswith(BUDGET_LINE)]
    if not lines:
        raise InputError(f"{README}에 `{BUDGET_LINE}` 줄이 없습니다")
    budget = {}
    for key, pattern in BUDGET.items():
        match = pattern.search(lines[0])
        if not match:
            raise InputError(f"{README} 분량 예산에 `{pattern.pattern}` 값이 없습니다")
        budget[key] = int(match.group(1).replace(",", ""))
    return budget


def concept_sources(root: Path) -> dict[str, str]:
    lines = read_required(root, STRUCTURE).split("\n")
    table = ac_ids.section_table(lines, CONCEPT_HEADING, CONCEPT_COLUMNS)
    sources = {}
    for row, line in zip(table.rows, table.line_numbers):
        match = SOURCE.search(row["원본"])
        if not CONCEPT_ID.match(row["ID"]) or not match:
            raise InputError(f"{STRUCTURE} {line}행: ID는 `K<n>`, 원본 칸에 백틱 경로가 있어야 합니다")
        sources[row["ID"]] = match.group(1)
    return sources


def resolve(source: str, target: str) -> str:
    """`source` 파일 안 링크 `target`을 project 폴더 기준 경로로."""
    path = target.split("#", 1)[0]
    return os.path.normpath(os.path.join(os.path.dirname(source), path)).replace(os.sep, "/")


def read_with(inputs: Inputs, rel: str) -> list[tuple[str | None, list[str], list[str]]]:
    """파일 머리(첫 제목 전)의 `함께 읽음` 줄마다 (구간, 목록, 조건부 목록)."""
    groups = []
    for line in (inputs.text(rel) or "").split("\n"):
        if ac_ids.HEADING.match(line):
            break
        match = READ_WITH.match(line.strip())
        if match:
            base, _, extra = match.group("rest").partition(CONDITIONAL)
            groups.append((match.group("part"), [resolve(rel, t) for t in LINK.findall(base)],
                           [resolve(rel, t) for t in LINK.findall(extra)]))
    if len(groups) > 1 and any(part is None for part, _, _ in groups):
        raise InputError(f"{rel}: `함께 읽음:`과 `함께 읽음(<구간>):` 줄을 함께 둘 수 없습니다")
    return groups or [(None, [], [])]


def context_key(stage: str, part: str | None) -> str:
    if part is None:
        return stage
    return part if part in stage.split("·") else f"{stage} {part}"


def unique(paths: list[str]) -> list[str]:
    return list(dict.fromkeys(paths))


def master_contexts(inputs: Inputs) -> list[Context]:
    lines = read_required(inputs.root, README).split("\n")
    table = ac_ids.section_table(lines, STAGE_HEADING, STAGE_COLUMNS)
    contexts = []
    for row, line in zip(table.rows, table.line_numbers):
        link, entry = LINK.search(row["파일"]), row["입구"].strip("` ")
        if not (row["단계"] and link and entry):
            raise InputError(f"{README} {line}행: 단계·파일 링크·입구 칸이 있어야 합니다")
        stage_file = resolve(README, link.group(1))
        for part, base, extra in read_with(inputs, stage_file):
            key = context_key(row["단계"], part)
            files = unique([README, stage_file, *base, f"skills/{entry}/SKILL.md"])
            contexts.append(Context(f"마스터 {key}", key, files, extra, inputs.budget["master"]))
    return contexts


def role_contexts(inputs: Inputs) -> list[Context]:
    contexts = []
    for name, rel in inputs.roles.items():
        part, base, extra = read_with(inputs, rel)[0]
        contexts.append(Context(f"역할 {name}", name, unique([rel, *base]), extra, bundle.RULE_LIMIT))
    return contexts


def check_keys(inputs: Inputs, contexts: list[Context]) -> None:
    built = [c.key for c in contexts]
    if len(set(built)) != len(built):
        raise InputError(f"컨텍스트 이름이 겹칩니다: {', '.join(built)}")
    missing, extra = set(built) - set(inputs.contexts), set(inputs.contexts) - set(built)
    if missing or extra:
        raise InputError(f"{TOML} [contexts]와 단계 파일 표·[roles]가 다릅니다 "
                         f"(.toml에 없음: {', '.join(sorted(missing)) or '-'} / 표에 없음: {', '.join(sorted(extra)) or '-'})")
    unknown = sorted({k for ks in [*inputs.contexts.values(), *inputs.files.values()] for k in ks} - set(inputs.sources))
    if unknown:
        raise InputError(f"{TOML}의 개념 {', '.join(unknown)}이 {STRUCTURE} 개념 표에 없습니다")


# ---------------------------------------------------------------- 컨텍스트마다 검사

def dup_lines(text: str) -> set[str]:
    lines, found = text.split("\n"), set()
    for i, raw in enumerate(lines):
        line = " ".join(raw.split())
        if len(line) < DUP_MIN or READ_WITH.match(line) or LINK_ONLY.match(line) or SEP_LINE.match(line):
            continue
        if line.startswith("|") and i + 1 < len(lines) and SEP_LINE.match(lines[i + 1].strip()):
            continue  # 표 머리
        found.add(line)
    return found


def check_missing(ctx: Context, inputs: Inputs, report: Report) -> int:
    count = 0
    for concept in inputs.contexts[ctx.key]:
        source = inputs.sources[concept]
        if source not in ctx.files:
            where = " (조건부에만 있음)" if source in ctx.conditional else ""
            report.add(1, f"빠진 것: {ctx.name} {concept} 원본 {source}{where}")
            count += 1
    return count


def check_unused(ctx: Context, inputs: Inputs, report: Report) -> int:
    count, wanted = 0, set(inputs.contexts[ctx.key])
    for rel in unique(ctx.files + ctx.conditional):
        concepts = inputs.files.get(rel, [])
        if not wanted & set(concepts):
            detail = f"붙는 개념 {', '.join(concepts)}" if concepts else "붙는 개념 없음"
            report.add(1, f"안 쓰는 것: {ctx.name} {rel} ({detail})")
            count += 1
    return count


def check_duplicates(ctx: Context, inputs: Inputs, report: Report) -> int:
    seen: dict[str, str] = {}
    count = 0
    for rel in unique(ctx.files + ctx.conditional):
        for line in sorted(dup_lines(inputs.text(rel) or "")):
            first = seen.setdefault(line, rel)
            if first != rel:
                report.add(1, f"중복: {ctx.name} {first} · {rel}: \"{line[:DUP_MIN]}…\"")
                count += 1
    return count


def check_context(ctx: Context, inputs: Inputs, report: Report) -> None:
    head = len(report.out)
    absent = [rel for rel in unique(ctx.files + ctx.conditional) if inputs.text(rel) is None]
    for rel in absent:
        report.add(2, f"없는 파일: {ctx.name} {rel}")
    counts = (check_missing(ctx, inputs, report), check_unused(ctx, inputs, report),
              check_duplicates(ctx, inputs, report))
    # 조건부 문서까지 읽는 경우를 기준으로 분량을 잰다. 여러 경로로 참조한 같은 문서는 한 번만 센다.
    total = sum(len(inputs.text(rel) or "") for rel in unique(ctx.files + ctx.conditional))
    if total > ctx.limit:
        report.add(1, f"예외 필요: {ctx.name} {total - ctx.limit}")
        report.exceeded += 1
    extra = f" (조건부: {', '.join(ctx.conditional)})" if ctx.conditional else ""
    report.out[head:head] = [
        f"{PREFIX} {ctx.name}: {total}자 / 상한 {ctx.limit} — 빠진 것 {counts[0]}, 안 쓰는 것 {counts[1]}, 중복 {counts[2]}",
        f"  목록: {', '.join(ctx.files)}{extra}",
    ]


def check_concept_files(inputs: Inputs, report: Report) -> None:
    """`rules/`·`council/roles/`의 파일마다 붙는 개념이 하나 이상."""
    paths = sorted([*inputs.root.glob("rules/*.md"), *inputs.root.glob("council/roles/*.md")])
    rels = [p.relative_to(inputs.root).as_posix() for p in paths]
    bare = [rel for rel in rels if not inputs.files.get(rel)]
    report.out.append(f"{PREFIX} rules·roles 파일 {len(rels)}개: 개념 없음 {len(bare)}")
    for rel in bare:
        report.add(1, f"개념 없음: {rel}")


def description(text: str, rel: str) -> str:
    """머리 `description:` 한 줄 값. 여러 줄 값(`>`·`|`, 이어지는 들여쓴 줄, 빈 값)은 셀 수 없어 InputError(exit 2)."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return ""
    for i, line in enumerate(lines[1:], 1):
        if line.strip() == "---":
            break
        if line.startswith("description:"):
            value = line.removeprefix("description:").strip()
            follows = i + 1 < len(lines) and lines[i + 1][:1] in (" ", "\t")
            if not value or value[0] in ">|" or follows:
                raise InputError(f"{rel}: description이 한 줄 값이 아닙니다(여러 줄 값은 셀 수 없음)")
            return value
    return ""


def check_always(inputs: Inputs, report: Report) -> None:
    agents = len(read_required(inputs.root, AGENTS))
    skills = sorted(inputs.root.glob("skills/*/SKILL.md"))
    described = sum(len(description(p.read_text(encoding="utf-8"), p.relative_to(inputs.root).as_posix()))
                    for p in skills)
    total, limit = agents + described, inputs.budget["always"]
    report.out.append(f"{PREFIX} 늘 읽힘: {total}자 / 상한 {limit} ({AGENTS} {agents} + SKILL.md {len(skills)}개 description {described})")
    if total > limit:
        report.add(1, f"예외 필요: 늘 읽힘 {total - limit}")
        report.exceeded += 1


def evaluate(root: Path, approved: str | None) -> tuple[int, list[str]]:
    contexts, roles, files = load_toml(root)
    inputs = Inputs(root, contexts, roles, files, concept_sources(root), read_budget(root))
    all_contexts = master_contexts(inputs) + role_contexts(inputs)
    check_keys(inputs, all_contexts)
    report = Report()
    for ctx in all_contexts:
        check_context(ctx, inputs, report)
    check_concept_files(inputs, report)
    check_always(inputs, report)
    return finish(report, approved)


def finish(report: Report, approved: str | None) -> tuple[int, list[str]]:
    code = report.code
    over_only = code == 1 and all(not line.startswith("  - ") or "예외 필요: " in line for line in report.out)
    if report.exceeded and approved:
        report.out.append(f"{PREFIX} 분량 예산 예외 승인: \"{approved}\"")
        code = 0 if over_only else code
    labels = {0: "통과", 1: "실패", 2: "입력 오류"}
    problems = sum(line.startswith("  - ") for line in report.out)
    return code, report.out + [f"{PREFIX} 결과: {labels[code]} (지적 {problems}건)", LIMIT]


# ---------------------------------------------------------------- 실행

def fail_input(message: str) -> int:
    print(f"{PREFIX} 입력 오류: {message}")
    print(f"{PREFIX} 결과: 입력 오류")
    print(LIMIT)
    return 2


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:  # 인자 오류도 exit 2와 한계 문장으로 끝낸다
        sys.exit(fail_input(message))


def main(argv: list[str] | None = None) -> int:
    parser = _Parser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", required=True, help="project 폴더 (README·단계 파일·STRUCTURE.md·harness/stage_read.toml)")
    parser.add_argument("--limit-approved", help="분량 예산 초과 사용자 승인 문구")
    args = parser.parse_args(argv)
    root = Path(args.root)
    if not root.is_dir():
        return fail_input(f"--root {args.root}가 폴더가 아닙니다")
    try:
        code, out = evaluate(root, args.limit_approved)
    except (InputError, OSError, UnicodeDecodeError) as exc:
        return fail_input(str(exc))
    print("\n".join(out))
    return code


if __name__ == "__main__":
    sys.exit(main())
