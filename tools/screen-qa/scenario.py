"""화면 QA 시나리오의 조합·관찰·로그인 표."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

AXES = ("축", "값", "조작", "출처")
ITEMS = ("항목", "측정", "기준")
LOGIN = ("항목", "값")
LOGIN_KEYS = ("사용자칸", "비밀번호칸", "제출", "들어간뒤")


class InputError(ValueError):
    pass


@dataclass(frozen=True)
class Step:
    kind: str
    selector: str = ""
    argument: str = ""


@dataclass(frozen=True)
class Item:
    name: str
    step: Step
    expect_bar: bool


@dataclass
class Screen:
    basis: str
    axes: dict[str, dict[str, Step]]
    items: list[Item]


def sections(path: Path) -> dict[str, list[str]]:
    result = {}
    current = None
    fence = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        marker = line[:3]
        if fence:
            if line.startswith(fence):
                fence = ""
            continue
        if marker in ("```", "~~~"):
            fence = marker
            continue
        heading = re.match(r"^(#{1,3})\s+(.*)$", line)
        if heading:
            current = heading[2] if heading[1] == "###" else None
            if current in result:
                raise InputError("중복된 시나리오 절")
            if current is not None:
                result[current] = []
        elif current is not None:
            result[current].append(line)
    return result


def cells(line: str) -> tuple[str, ...]:
    return tuple(cell.strip().removeprefix("`").removesuffix("`")
                 if cell.strip().startswith("`") and cell.strip().endswith("`")
                 else cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1]))


def table(lines: list[str], header: tuple[str, ...]) -> list[tuple[str, ...]]:
    for index, line in enumerate(lines):
        if line.startswith("|") and line.endswith("|") and cells(line) == header:
            rows = []
            for row in lines[index + 2:]:
                if not row.startswith("|"):
                    break
                if not row.endswith("|") or len(cells(row)) != len(header):
                    raise InputError("표 열 개수가 맞지 않음")
                rows.append(tuple(cell.replace(r"\|", "|") for cell in cells(row)))
            if (index + 1 < len(lines) and rows
                    and len(cells(lines[index + 1])) == len(header)
                    and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells(lines[index + 1]))):
                return rows
    raise InputError("필수 시나리오 표 없음 또는 형식 오류")


def selector_step(raw: str, positional: dict[str, tuple[str, ...]], direct: tuple[str, ...]) -> Step:
    kind, sep, tail = raw.partition(":")
    if sep and tail.strip():
        if kind in direct:
            return Step(kind, tail)
        selector, _, argument = tail.rpartition(":")
        if selector.strip() and argument in positional.get(kind, ()):
            return Step(kind, selector, argument)
    raise InputError("선택자 또는 조작·측정 형식 오류")


def action(raw: str) -> Step:
    if raw in ("없음", "headful"):
        return Step(raw)
    if re.fullmatch(r"viewport:[1-9][0-9]*x[1-9][0-9]*", raw):
        return Step("viewport", argument=raw.split(":", 1)[1])
    return selector_step(raw, {"scroll": ("top", "end-x", "end-y")}, ("click",))


def item(name: str, raw: str, criterion: str) -> Item:
    if not name or re.search(r"\s", name) or not criterion:
        raise InputError("관찰 항목 이름 또는 기준 오류")
    if raw == "오류0":
        return Item(name, Step(raw), False)
    step = selector_step(raw, {"스크롤바": ("x", "y")}, ("보임", "안보임", "있음", "없음"))
    if step.kind != "스크롤바":
        return Item(name, step, False)
    match = re.search(r"폭\s*([>=])\s*0", criterion)
    if not match:
        raise InputError("스크롤바 기준은 폭 > 0 또는 폭 = 0")
    return Item(name, step, match[1] == ">")


def parse_screen(lines: list[str]) -> Screen:
    bases = [line.partition(":")[2].strip() for line in lines if line.startswith("기준:")]
    if len(bases) != 1 or not bases[0]:
        raise InputError("기준 선택자 줄 필요")
    axes: dict[str, dict[str, Step]] = {}
    for axis, value, raw, _ in table(lines, AXES):
        if not axis or not value or value in axes.get(axis, {}) or any(c in axis + value for c in "\t="):
            raise InputError("축 이름·값 누락, 중복 또는 형식 오류")
        # 조합 생성기는 축과 값의 입력 순서를 사용한다. 시나리오 표 순서를 유지해야 보고서에서 같은 조합을 찾을 수 있다.
        axes.setdefault(axis, {})[value] = action(raw)
    items = [item(*row) for row in table(lines, ITEMS)]
    if len({row.name for row in items}) != len(items):
        raise InputError("관찰 항목 이름 중복")
    if "실행 환경" not in axes and any(row.step.kind == "스크롤바" for row in items):
        raise InputError("스크롤바 측정에 실행 환경 축 필요")
    return Screen(bases[0], axes, items)


def screen_group(path: Path, name: str) -> dict[str, Screen]:
    prefix = "조합:"
    screens = {key[len(prefix):].strip(): lines for key, lines in sections(path).items()
               if key.startswith(prefix)}
    if name not in screens:
        raise InputError("요청한 조합 절 없음")
    target = parse_screen(screens[name])
    basis = f"기준: {target.basis}"
    return {key: target if key == name else parse_screen(lines)
            for key, lines in screens.items()
            if key == name or any(re.sub(r"^기준:\s*", "기준: ", line) == basis for line in lines)}


def login_selectors(path: Path) -> dict[str, str]:
    rows = table(sections(path).get("로그인", []), LOGIN)
    selectors = dict(rows)
    if len(rows) != len(LOGIN_KEYS) or selectors.keys() != set(LOGIN_KEYS) or not all(selectors.values()):
        raise InputError("로그인 표 형식 오류")
    return selectors
