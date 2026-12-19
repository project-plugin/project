"""Session decisions for the project skill. No subprocess, ledger write or API access."""

import argparse
import json
import math
from pathlib import Path
import re
import sys

from entry import entry
from planner import plan, require, words


def route(data):
    """Return skill references, never shell commands or an implicit authorization."""
    skill = Path(__file__).resolve().parents[2] / "council" / "roles"
    needs = words(data["needs"])
    roles = {
        "planner",
        "backend",
        "frontend",
        "infra",
        "designer",
        "tech-lead",
        "ai-modeler",
        "data-domain",
        "domain-expert",
        "data-analyst",
    }
    require(set(needs) <= roles, "지원하지 않는 관점")
    refs = [skill / (role + ".md") for role in dict.fromkeys(needs)]
    require(all(p.is_file() for p in refs), "체크리스트 누락")
    mode = data["purpose"]
    require(
        mode in ("tool", "work", "alternative", "challenge", "review", "qa"),
        "purpose 오류",
    )
    if mode in ("challenge", "review", "qa"):
        return {"context": "fresh", "readonly": True, "isolation_required": True}
    context = {"tool": "script", "work": "inline", "alternative": "fork"}[mode]
    if context == "fork" and data.get("copy_allowed") is not True:
        context = "fresh"
    return {"context": context, "skills": [p.name for p in refs]}


def candidate(data):
    writer = data["writer"]
    rule = data["exclude"]
    require(
        isinstance(writer, str) and writer.strip() == writer and writer,
        "작성 모델 누락",
    )
    require(rule in ("none", "model", "family"), "exclude 오류")
    families = data.get("families", {})
    require(isinstance(families, dict), "계열 표 필요")
    words(list(families.values()))
    allowed = words(data["allowed"])
    available = words(data["available"])
    for name in allowed:
        if name not in available or (rule != "none" and name == writer):
            continue
        if rule == "family":
            if (
                not families.get(writer)
                or not families.get(name)
                or families[name] == families[writer]
            ):
                continue
        return name
    return None


def review(data):
    missing = {"status": "미확인"}
    # 같은 대화에서 자기 코드를 검토한 결과가 독립 검토로 기록되지 않도록 배정 전에 확인한다.
    if data["context"] != "fresh" or data["isolated"] is not True:
        return {**missing, "reason": "격리 불가"}
    name = candidate(data)
    if not name:
        return {**missing, "reason": "배정 충돌"}
    head = data["head"]
    require(re.fullmatch("[a-f0-9]{40}", head), "head SHA 오류")
    if "evidence" not in data:
        return {**missing, "model": name, "reason": "판정 대기"}
    result = data["evidence"]
    if (
        result["head"] != head
        or result["model"] != name
        or not result["source"].strip()
        or result["status"] not in ("통과", "실패")
    ):
        return {**missing, "reason": "증거 재확인"}
    return {
        "status": result["status"],
        "head": head,
        "model": name,
        "source": result["source"],
    }


def delta(a, b):
    for value in (a, b):
        if value is None:
            continue
        require(
            type(value) in (float, int) and math.isfinite(value) and value >= 0,
            "측정값 오류",
        )
    return "미측정" if a is None or b is None else b - a


def compare(data):
    pairs = [("A", "B"), ("B", "C"), ("C", "Cprime"), ("Cprime", "D")]
    require(data.keys() <= {"A", "B", "C", "Cprime", "D"}, "실험군 오류")
    metrics = ("minutes", "tokens", "retries", "interventions", "defects")
    for row in data.values():
        require(isinstance(row, dict) and row.keys() <= set(metrics), "지표 이름 오류")
    result = {}
    for a, b in pairs:
        result[b + "-" + a] = {
            key: delta(data.get(a, {}).get(key), data.get(b, {}).get(key))
            for key in metrics
        }
    return result


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "JSON 키 중복")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("entry", "route", "plan", "review", "compare"))
    parser.add_argument("input", type=Path, help="JSON 파일 또는 표준 입력(-)")
    parser.add_argument("--ledger", type=Path)
    args = parser.parse_args()
    try:
        raw = (
            sys.stdin.read()
            if str(args.input) == "-"
            else args.input.read_text(encoding="utf-8")
        )
        data = json.loads(raw, object_pairs_hook=unique)
        require(isinstance(data, dict), "JSON 객체 필요")
        if args.mode == "plan":
            require(args.ledger, "--ledger 필요")
            output = plan(args.ledger.read_text(encoding="utf-8"), data)
        else:
            output = {
                "entry": entry,
                "route": route,
                "review": review,
                "compare": compare,
            }[args.mode](data)
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return int(args.mode == "review" and output["status"] != "통과")
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OverflowError,
    ) as err:
        print(f"입력 오류: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
