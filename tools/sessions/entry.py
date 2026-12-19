"""Resolve a single next step from the host's interpretation. Never execute it."""

import re

from planner import require, words


SINGLE = {
    "brief": "brief",
    "plan": "plan",
    "debate": "council",
    "mockup": "ui-mockup",
    "ontology": "ontology",
}
GOALS = set(SINGLE) | {
    "answer",
    "clarify",
    "setup",
    "integration",
    "resume",
    "mechanical",
    "design",
    "change",
    "close",
}
OPTIONS = {
    "goal",
    "mode",
    "stage",
    "candidates",
    "decision",
    "drafting",
    "question",
    "explicit",
    "finished",
    "start_ref",
    "design_ref",
    "ready_ref",
}


def validate(data):
    require(data.keys() <= OPTIONS, "알 수 없는 진입 조건")
    require(data["goal"] in GOALS, "목표 오류")
    require(data["mode"] in ("auto", "consult", "read"), "진행 방식 오류")
    stage = data.get("stage")
    require(stage is None or (type(stage) is int and 0 <= stage <= 9), "단계 오류")
    for key in ("decision", "explicit", "finished", "drafting"):
        require(type(data.get(key, False)) is bool, f"{key}는 boolean 필요")
    if "question" in data:
        words([data["question"]])
    for key in ("start_ref", "design_ref", "ready_ref"):
        if key in data:
            words([data[key]])
            require(data[key] not in ("-", "없음", "미확인"), "근거 확인 필요")


def wait(reason):
    return {"action": "wait", "reason": reason}


def select(skill):
    return {"action": "skill", "skill": skill}


def resume(data):
    slugs = list(dict.fromkeys(words(data.get("candidates", []))))
    require(
        all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+){1,3}", s) for s in slugs),
        "복원 후보 slug 오류",
    )
    if not slugs:
        return wait("복원 대상 단서 필요")
    if len(slugs) > 1:
        return {**wait("복원 대상 선택"), "candidates": slugs}
    return {**select("milestone"), "slug": slugs[0]}


def design(data):
    if not data.get("start_ref"):
        return wait("착수 승인 대기")
    if data.get("design_ref"):
        return wait("승인 후 원장 단계 확인")
    if not data.get("drafting"):
        return wait("설계 승인 대기")
    return select("design")


def package(data):
    stage = data.get("stage")
    goal = data["goal"]
    if goal == "close" and stage not in (8, 9):
        return wait("종료 단계 확인")
    if stage is None:
        if any(
            key in data for key in ("start_ref", "design_ref", "ready_ref", "drafting")
        ):
            return wait("기존 작업 단계 복원 필요")
        return select("intake")
    if stage == 0:
        if data.get("start_ref"):
            return wait("승인 후 원장 단계 확인")
        return select("intake") if data.get("drafting") else wait("착수 승인 대기")
    if stage == 1:
        return design(data)
    if goal == "design":
        return wait("기존 설계 변경 범위 확인")
    if not data.get("design_ref"):
        return wait("설계 승인 대기")
    if stage <= 7:
        return select("run")
    return select("close") if data.get("ready_ref") else wait("Draft 게이트 확인")


def choose(data):
    goal = data["goal"]
    # 조회 요청은 읽기 모드에서도 출처 추적이 필요하다. 조회 범위를 정해야 할 때만 먼저 사용자에게 묻는다.
    if goal == "ontology":
        return wait(data.get("question", "조회 범위 확인")) if data.get("decision") else select("ontology")
    if data["mode"] == "read" or goal == "answer":
        return {"action": "answer"}
    if goal == "clarify" or data.get("decision"):
        return wait(data.get("question", "결정 사항과 선택지 확인"))
    if goal in SINGLE:
        return select(SINGLE[goal])
    if goal == "resume":
        return resume(data)
    if goal == "mechanical":
        return {"action": "git-workflow"}
    if goal == "setup":
        return select("init") if data.get("explicit") else wait("초기 설정 요청 확인")
    if goal == "integration":
        if data.get("explicit") and data.get("finished") and data.get("stage") is None:
            return select("integration-test")
        return wait("별도 통합 테스트 요청과 개발 종료 확인")
    return package(data)


def entry(data):
    validate(data)
    return {**choose(data), "mode": data["mode"]}
