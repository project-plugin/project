"""F-PL-28 §3.3. Markdown 관계에서 보관함의 그래프 규칙, 범례와 Canvas를 만든다."""

from collections import defaultdict
from map_sources import InputError
from colorsys import hls_to_rgb
from itertools import chain
import json
from pathlib import PurePosixPath
import re
from unicodedata import normalize

ROLES = {
    "project": ("과제", "#668BFF"),
    "repo": ("저장소", "#668BFF"),
    "module": ("모듈", "#668BFF"),
    "requirement": ("요구", "#AD72ED"),
    "decision": ("결정", "#D48AF0"),
    "work": ("업무", "#AD72ED"),
    "package": ("작업 묶음", "#7270DC"),
    "feature": ("기능", "#AD72ED"),
    "design": ("설계", "#62C4F5"),
    "code": ("구현", None),
    "api": ("인터페이스", "#F08B36"),
    "data": ("데이터", "#E5BE46"),
    "test": ("검증", "#EE70A6"),
    "problem": ("문제", "#ED5656"),
    "retro": ("회고", "#D48AF0"),
    "unknown": ("미분류 · 분류 필요", "#B6C543"),
}
BASE = (
    "#27AE77 #348AD8 #DE943F #26BACA #C45796 #99B63B #9864CB #CD6750 "
    "#168F8C #85A0E0 #D4A823 #78BE85 #A26D4E #5069C9 #DA7790 #45A6A1"
).split()
LEGEND = "색상 범례.md"


def _wheel():
    # 천분의 일 도 단위. 30,000번 뒤에는 첫 각도로 돌아온다.
    for i in range(30000):
        rgb = hls_to_rgb(i * 137508 % 360000 / 360000, .55, .65)
        yield "#" + "".join(f"{round(c * 255):02X}" for c in rgb)


def _palette(repos, saved):
    used = {color for _, color in ROLES.values()}
    palette = {}
    for key, color in saved.items():
        if not re.fullmatch("#[0-9a-fA-F]{6}", color) or color.upper() in used:
            raise InputError("색상 충돌 · 미리보기에서 고정색 중복 또는 형식을 확인하세요")
        palette[key] = color.upper()
        used.add(color.upper())
    # 사라진 키도 보관한다. 다시 들어오면 같은 색을 사용한다.
    available = (c for c in chain(BASE, _wheel()) if c not in used)
    for key in sorted(repos.keys() - palette.keys()):
        color = next(available, None)
        if not color:
            raise InputError("색상 충돌 · 미리보기에서 구현색 부족을 확인하세요")
        palette[key] = color
        used.add(color)
    return palette


def _legend(project, palette):
    lines = [
        "# 색상 범례", "", f"**{project['title']}** · [과제 개요 열기](<지도/과제 개요.canvas>)", "",
        "화살표의 문구는 출발 노트에서 도착 노트로 읽습니다. 카드에서 원문과 근거를 확인하세요.",
        "", "## 노트 유형", "", "| 유형 | 색상 |", "| --- | --- |",
    ]
    types = defaultdict(list)
    for label, color in ROLES.values():
        if color:
            types[color].append(label)
    types[ROLES["project"][1]].append("지도")
    lines.extend(f"| {' · '.join(labels)} | `{color}` |" for color, labels in types.items())
    lines.extend([
        "", "## 저장소별 구현", "", "저장소 안에서도 시험과 인터페이스 명세는 유형 색상을 따릅니다.",
        "", "| 저장소 | 고정 키 | 구현색 |", "| --- | --- | --- |",
    ])
    for key, color in sorted(palette.items()):
        name = project["repos"].get(key, "보류").replace("|", r"\|")
        lines.append(f"| {name} | `{key}` | `{color}` |")
    return "\n".join(lines) + "\n"


def _rules(state, prefix):
    scopes = {}
    for key, path in state["paths"].items():
        folder, _, _ = path[len(prefix):].rpartition("/")
        scope = prefix + folder + "/" if folder else path
        scopes[scope] = state["colors"][key]
    scopes[prefix + "지도/"] = scopes[prefix + LEGEND] = ROLES["project"][1]
    if any('"' in path or "\\" in path for path in scopes):
        raise InputError("그래프 경로 확인 필요")
    return [
        {"query": f'path:"{path}"', "color": {"a": 1, "rgb": int(scopes[path][1:], 16)}}
        for path in sorted(scopes, key=lambda p: (-len(p), p))
    ]


def _fold(value):
    return normalize("NFC", value).casefold()


def _matches(query, path):
    # 임의의 사용자 질의는 노트 본문을 읽지 않고 배제할 수 없으므로 성공으로 간주하지 않는다.
    match = re.fullmatch(r'path:\s*(?:"([^"]+)"|([^\s"]+))', query.strip(), re.I)
    if not match:
        return None
    value = match[1] or match[2]
    if value.startswith("/"):
        return None
    return _fold(value) in _fold(path)


def first_color(groups, path):
    """첫 일치색을 돌려준다. 판별할 수 없는 선행 규칙은 적용 전에 검토한다."""
    for rule in groups:
        matches = _matches(rule["query"], path)
        if matches is None:
            raise InputError("색상 충돌 · 개인 규칙의 첫 일치색을 미리보기에서 확인하세요")
        if matches:
            return f"#{rule['color']['rgb']:06X}"
    return None


def merge_graph(settings: dict, state: dict, previous: dict | None = None) -> dict:
    """관리하던 규칙 묶음만 교체한다. 원본 설정과 타 과제 규칙의 상대 순서를 보존한다."""
    old = (previous or {}).get("rules", [])
    groups = list(settings.get("colorGroups", []))
    if old:
        if old[0] not in groups:
            raise InputError("색상 충돌 · 기존 규칙 변경을 미리보기에서 확인하세요")
        start = groups.index(old[0])
        if groups[start:start + len(old)] != old:
            raise InputError("색상 충돌 · 기존 규칙 순서를 미리보기에서 확인하세요")
    else:
        start = len(groups)
    groups[start:start + len(old)] = state["rules"]
    for key, path in state["paths"].items():
        actual = first_color(groups, path)
        expected = state["colors"][key]
        if actual != expected:
            raise InputError(f"색상 충돌 · 첫 일치색 {actual} · 범례 미리보기 {expected}")
    return {**settings, "colorGroups": groups}


def _work_ids(root, notes, adjacent):
    # 공유 요구에서 다른 업무의 결정으로, 공유 구현에서 다른 기능으로 건너가지 않는다.
    direct = {k for k in adjacent[root] if notes[k]["type"] not in {"project", "repo", "work"}}
    features = {k for k in direct if notes[k]["type"] == "feature"}
    related = {k for f in features for k in adjacent[f]
               if notes[k]["type"] in {"code", "test", "design", "api", "data"}}
    implementations = {k for k in direct | related if notes[k]["type"] == "code"}
    evidence = {k for i in implementations for k in adjacent[i]
                if notes[k]["type"] in {"test", "api", "data", "problem", "retro"}}
    return {root} | direct | related | evidence


def _views(notes):
    adjacent = defaultdict(set)
    owners = defaultdict(set)
    overview = set()
    for key, note in notes.items():
        if note["type"] in {"project", "repo", "work"}:
            overview.add(key)
        if note.get("repo"):
            owners[note["repo"]].add(key)
        for _, target in note["links"]:
            adjacent[key].add(target)
            adjacent[target].add(key)
    yield "home", "지도/과제 개요.canvas", overview
    for key in sorted(overview - {"home"}):
        note = notes[key]
        name = PurePosixPath(note["path"]).stem
        if note["type"] == "work":
            yield key, f"지도/업무 · {name}.canvas", _work_ids(key, notes, adjacent)
        else:
            repo = key.removeprefix("repo-")
            yield key, f"지도/저장소 · {name}.canvas", (owners[repo] - {"home"}) | {key}


def _overlaps(a, b):
    return all(a[axis] < b[axis] + b[size] and b[axis] < a[axis] + a[size]
               for axis, size in (("x", "width"), ("y", "height")))


def _place(card, placed):
    while blocked := [other for other in placed if _overlaps(card, other)]:
        card["y"] = max(other["y"] + other["height"] for other in blocked) + 96


def _frame(kind, repo, cards, repos):
    left = min(c["x"] for c in cards)
    top = min(c["y"] for c in cards)
    right = max(c["x"] + c["width"] for c in cards)
    bottom = max(c["y"] + c["height"] for c in cards)
    label = ROLES[kind][0] + (f" · {repos[repo]}" if repo else "")
    return {
        "type": "group", "id": f"group:{kind}:{repo}", "label": f"{label}  ·  {len(cards)}",
        "x": left - 32, "y": top - 44, "width": right - left + 64, "height": bottom - top + 76,
        "color": cards[0]["color"],
    }


def _columns(roles, buckets):
    # Avoid a single column hundreds of cards high in service repositories.
    from math import ceil, sqrt
    cursor, columns, widths = 0, {}, {}
    for role in roles:
        count = max(len(ids) for (k, _), ids in buckets.items() if k == role)
        columns[role] = cursor
        widths[role] = 1 if count <= 7 else ceil(sqrt(count / 2))
        cursor += widths[role]
    return columns, widths


def _layout(notes, ids, state, repos, old):
    buckets = defaultdict(list)
    for key in sorted(ids):
        note = notes[key]
        kind = note["type"]
        buckets[kind, note["repo"] if kind == "code" else ""].append(key)
    groups, cards = [], {}
    placed = [c for c in old.values() if c["type"] != "group"]
    # 개요는 과제 양옆에 진입점을 두고, 상세는 역할별로 왼쪽에서 오른쪽으로 읽는다.
    order = ("repo", "project", "work") if "home" in ids else ROLES
    roles = [role for role in order if role in {kind for kind, _ in buckets}]
    columns, widths = _columns(roles, buckets)
    offsets = defaultdict(int)
    if "home" in ids:
        offsets["project"] = (max((len(v)-1)//widths[k] for (k, _), v in buckets.items())) * 164
    for kind, repo in sorted(buckets, key=lambda pair: (columns[pair[0]], pair[1])):
        members = []
        top = offsets[kind]
        for i, key in enumerate(buckets[kind, repo]):
            card = {
                "x": (columns[kind] + i % widths[kind]) * 560, "y": top + i // widths[kind] * 328, "width": 364, "height": 232,
                **old.get(key, {}), "id": key, "type": "file",
                "file": state["paths"][key], "color": state["colors"][key],
            }
            if key not in old:
                # 새 카드끼리는 열 간격과 다음 행 시작점으로 분리된다.
                _place(card, placed)
                placed.append(card)
            offsets[kind] = max(offsets[kind], card["y"] + card["height"] + 96)
            cards[key] = card
            members.append(card)
        groups.append(_frame(kind, repo, members, repos))
        offsets[kind] += 88
    return groups + list(cards.values()), cards


def _edges(notes, cards):
    for key, source in cards.items():
        for verb, target in sorted(notes[key]["links"]):
            if target not in cards:
                continue
            dest = cards[target]
            if source["x"] == dest["x"]:
                sides = ("bottom", "top") if source["y"] < dest["y"] else ("top", "bottom")
            else:
                sides = ("right", "left") if source["x"] < dest["x"] else ("left", "right")
            yield {
                "id": f"edge:{key}:{verb}:{target}", "label": verb,
                "fromNode": key, "toNode": target, "fromSide": sides[0], "toSide": sides[1],
                "toEnd": "arrow", "color": source["color"],
            }


def _prior_cards(before, previous):
    old = {}
    for card in before.get("nodes", []):
        key = card["id"]
        if key.startswith("group:"):
            continue
        if key in old:
            raise InputError("지도 카드 중복")
        if key in previous.get("paths", {}):
            if card.get("file") != previous["paths"][key]:
                raise InputError("기존 카드 경로 변경 · 지도 확인 필요")
            if card.get("color") != previous["colors"][key]:
                raise InputError("색상 충돌 · 기존 카드와 범례 미리보기를 확인하세요")
        old[key] = card
    # 사람이 옮긴 좌표끼리 겹치면 임의로 되돌리지 않는다.
    active = []
    for card in sorted((c for c in old.values() if c["type"] != "group"), key=lambda c: c["y"]):
        active = [c for c in active if c["y"] + c["height"] > card["y"]]
        if any(_overlaps(card, c) for c in active):
            raise InputError("기존 지도 카드 겹침")
        active.append(card)
    return old


def _canvas(notes, ids, state, repos, before, previous):
    old = _prior_cards(before, previous)
    manual = old.keys() - ids - previous.get("paths", {}).keys()
    if any(old[k]["type"] == "file" and old[k]["file"] not in state["paths"].values() for k in manual):
        raise InputError("수동 카드의 참조 경로 확인 필요")
    nodes, cards = _layout(notes, ids, state, repos, old)
    nodes.extend(old[key] for key in sorted(manual))
    edges = list(_edges(notes, cards))
    edges.extend(e for e in before.get("edges", []) if not e["id"].startswith("edge:"))
    live = {n["id"] for n in nodes}
    if any(e["fromNode"] not in live or e["toNode"] not in live for e in edges):
        raise InputError("수동 연결의 대상 변경 · 지도 확인 필요")
    return json.dumps({**before, "nodes": nodes, "edges": edges}, ensure_ascii=False, indent=2) + "\n"


def render(project: dict, notes: dict[str, dict], previous: dict, prefix: str = "") -> tuple[dict[str, str], dict]:
    """파일은 wiki 기준으로, 그래프 질의와 파일 카드는 보관함 기준으로 돌려준다."""
    repos = project["repos"]
    palette = _palette(repos, previous.get("palette", {}))
    state = {"palette": palette, "paths": {}, "colors": {}, "maps": {}}
    for key in sorted(notes):
        note = notes[key]
        state["paths"][key] = prefix + note["path"]
        state["colors"][key] = ROLES[note["type"]][1] or palette[note["repo"]]
    state["rules"] = _rules(state, prefix)
    files = {LEGEND: _legend(project, palette)}
    for root, path, ids in _views(notes):
        if path in files:
            raise InputError("지도 파일명 중복")
        state["maps"][root] = path
        previous_path = previous.get("maps", {}).get(root, path)
        before = previous.get("canvases", {}).get(previous_path, {})
        files[path] = _canvas(notes, ids, state, repos, before, previous)
    return files, state
