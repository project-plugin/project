"""Read-only scheduling of one wave. The milestone ledger owns task state."""

import re
import unicodedata
from graphlib import TopologicalSorter, CycleError
from pathlib import PurePosixPath


def require(value, message):
    if not value:
        raise ValueError(message)


def words(value):
    require(isinstance(value, list), "문자열 배열 필요")
    for part in value:
        require(
            isinstance(part, str) and part and part.strip() == part, "빈 값 또는 공백"
        )
    return value


def cells(line):
    return [
        v.strip() for v in line.strip().removeprefix("|").removesuffix("|").split("|")
    ]


def rows(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    require(not re.search(r"^대체됨:", text, re.M), "대체된 원장")
    sections = re.split(r"^## 일감[ \t]*$", text, flags=re.M)
    require(len(sections) == 2, "## 일감 절 1개 필요")
    section = re.split(r"^## ", sections[1], maxsplit=1, flags=re.M)[0]
    table = [
        cells(line) for line in section.splitlines() if line.strip().startswith("|")
    ]
    require(len(table) >= 3, "일감 표 누락")
    keys = table[0]
    require(
        len(keys) == len(table[1])
        and all(re.fullmatch(r":?-{3,}:?", value) for value in table[1]),
        "일감 표 구분선 오류",
    )
    require(
        len(keys) == len(set(keys))
        and {"저장소 issue", "depends_on", "단계", "상태", "결과"} <= set(keys),
        "일감 열 오류",
    )
    for row in table[2:]:
        yield dict(zip(keys, row, strict=True))


def graph(text):
    tasks = {}
    for row in rows(text):
        name = row["저장소 issue"]
        require(
            re.fullmatch(r"[^\s/#]+#[1-9]\d*", name) and name not in tasks,
            f"issue 오류 {name}",
        )
        deps = row["depends_on"]
        row["deps"] = [] if deps == "없음" else [v.strip() for v in deps.split(",")]
        tasks[name] = row
    for name, row in tasks.items():
        require(set(row["deps"]) <= tasks.keys(), f"{name} 선행 일감 누락")
    try:
        list(TopologicalSorter({k: v["deps"] for k, v in tasks.items()}).static_order())
    except CycleError as err:
        raise ValueError(f"의존 순환 {err.args[1]}") from err
    return tasks


def path(value):
    name = unicodedata.normalize("NFC", value.replace("\\", "/")).casefold()
    item = PurePosixPath(name)
    require(
        item.parts
        and not item.is_absolute()
        and ".." not in item.parts
        and not re.search(r"[:*?\[\]]", name),
        "상대 경로만 허용",
    )
    return item


def conflict(left, right):
    a, b = left.get("resources"), right.get("resources")
    if a is None or b is None or set(a).intersection(b):
        return True
    if left["repo"] != right["repo"]:
        return False
    return any(
        x.is_relative_to(y) or y.is_relative_to(x)
        for x in left["paths"]
        for y in right["paths"]
    )


def details(name, source):
    require(isinstance(source, dict), "일감 입력 오류")
    info = dict(source)
    info["repo"] = unicodedata.normalize("NFC", name.split("#")[0]).casefold()
    info["paths"] = [path(p) for p in words(info["paths"])]
    require(info["paths"], f"{name} 경로 누락")
    require(
        info.keys() <= {"repo", "paths", "resources", "risk", "state", "approval"},
        "알 수 없는 입력",
    )
    if "resources" in info:
        words(info["resources"])
    require(info["risk"] in ("normal", "high"), "risk 오류")
    require(
        info["state"] in ("idle", "running", "interrupted", "unknown", "failed"),
        "실행 상태 오류",
    )
    require(isinstance(info.get("approval", ""), str), "승인 근거 오류")
    return info


def reconcile(tasks, inputs):
    for name, info in inputs.items():
        row = tasks[name]
        if row["결과"]:
            require(info["state"] == "idle", f"{name} 원장 결과와 실행 상태 불일치")
        if row["결과"] == "완료":
            require(row["상태"] == "merge", f"{name} 완료 상태 확인 필요")
            require(
                all(tasks[key]["결과"] == "완료" for key in row["deps"]),
                f"{name} 선행 결과 불일치",
            )


def readiness(row, info, tasks):
    if row["결과"]:
        return "종료"
    if info["state"] == "running":
        return "실행 중"
    if info["state"] in ("unknown", "failed"):
        return "소유 확인" if info["state"] == "unknown" else "검증 실패"
    if not info.get("approval", "").strip():
        return "승인 대기"
    if any(tasks[dep]["결과"] != "완료" for dep in row["deps"]):
        return "선행 대기"
    if info["state"] == "interrupted":
        return "" if (row["단계"], row["상태"]) == ("3", "구현") else "복구 확인"
    return "" if (row["단계"], row["상태"]) == ("2", "대기") else "단계 확인"


MAX_ACTIVE = 2


def blocked(name, inputs, active, held, reserved, uncertain, recovering, limit):
    if uncertain:
        return "소유 확인"
    if recovering and inputs[name]["state"] != "interrupted":
        return "복구 대기"
    if len(active) >= limit or len(reserved | {name}) > MAX_ACTIVE:
        return "상한 대기"
    if any(conflict(inputs[name], other) for other in active + held):
        return "경로·자원 대기"
    return ""


def schedule(tasks, inputs, parallel):
    running = [k for k, v in inputs.items() if v["state"] == "running"]
    occupied = [inputs[k] for k in running]
    unfinished = {k for k, row in tasks.items() if not row["결과"]}
    implementing = {k for k in unfinished if tasks[k]["단계"] == "3"}
    # 원장의 구현 단계와 실행 상태가 어긋나면 어느 파일을 다른 작업이 쓰는지 확정할 수 없다.
    uncertain = any(
        v["state"] == "unknown" or (k in implementing and v["state"] == "idle")
        for k, v in inputs.items()
    )
    # Work under review still owns its paths but is not an active implementation.
    held = [
        inputs[k]
        for k in unfinished
        if inputs[k]["state"] == "failed"
        or (
            tasks[k]["단계"] in {"4", "5", "6", "7", "8"}
            and tasks[k]["상태"] != "merge"
        )
    ]
    recovering = any(v["state"] == "interrupted" for v in inputs.values())
    limit = MAX_ACTIVE if parallel and not recovering else 1
    reserved = implementing | set(running)
    output = []
    for name, row in tasks.items():
        data = inputs[name]
        reason = readiness(row, data, tasks)
        if not reason:
            reason = blocked(
                name, inputs, occupied, held, reserved, uncertain, recovering, limit
            )
        if not reason:
            occupied.append(data)
            reserved.add(name)
        output.append(
            {
                "id": name,
                "action": reason or "시작",
                "approval": data.get("approval"),
                "verification": "강화" if data["risk"] == "high" else "기본",
            }
        )
    return {"limit": limit, "tasks": output}


def plan(text, snapshot):
    tasks = graph(text)
    require(
        snapshot.keys() == {"tasks", "parallel"} and type(snapshot["parallel"]) is bool,
        "tasks와 parallel(boolean) 필요",
    )
    require(
        isinstance(snapshot["tasks"], dict)
        and snapshot["tasks"].keys() == tasks.keys(),
        "원장과 입력의 issue 불일치",
    )
    inputs = {k: details(k, snapshot["tasks"][k]) for k in tasks}
    reconcile(tasks, inputs)
    return schedule(tasks, inputs, snapshot["parallel"])
