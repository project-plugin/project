"""검토 범위와 실행 예산을 기존 기록에서 대조한다. JSON 입력만 읽고 호출·승인·쓰기는 하지 않는다."""

from __future__ import annotations

import argparse
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def strings(items):
    return isinstance(items, list) and all(isinstance(s, str) and s.strip() for s in items)


def sha(value):
    return isinstance(value, str) and bool(re.fullmatch("[0-9a-f]{40}", value))


# CP-27. 워크 패키지 밖의 짧은 경로와 워크 패키지 안의 간소화는 별개다.
def scope(data):
    if data.get("package") is False:
        return {"route": "short-path"}
    checks = (
        "package",
        "one_repo",
        "existing_criteria",
        "positive_and_negative",
        "fixed_commands",
        "replayable",
        "impact_known",
    )
    risks = (
        "contract",
        "auth",
        "migration",
        "shared_hook",
        "approval",
        "draft",
        "architecture",
        "screen",
        "deliverable",
    )
    # 알 수 없는 항목을 안전하다고 추측하지 않는다.
    reasons = [k for k in checks if data.get(k) is not True]
    reasons.extend(k for k in risks if data.get(k) is not False)
    return {"route": "standard" if reasons else "light", "reasons": reasons}


def reviewers(data):
    """영향을 증명한 역할만 생략할 수 있고 주요 지적이 남은 역할은 항상 포함한다."""
    all_roles = data["roles"]
    require(strings(all_roles) and all_roles, "기존 검토자 필요")
    if data.get("implementation_changed"):
        # 새 head 검증은 기존 미해결 지적을 대체하지 않는다. 누락된 목록은 보수적으로 처리한다.
        pending = data.get("unresolved")
        if not strings(pending):
            pending = all_roles
        require(set(pending) <= set(all_roles), "검토 역할 확인 필요")
        return {"roles": sorted(set(pending) | {"code_review", "qa"}), "rerun": True}
    impacted, pending = data.get("affected"), data.get("unresolved")
    if (
        data.get("evidence_unchanged") is not True
        or data.get("shared_change") is not False
        or not strings(impacted)
        or not strings(pending)
    ):
        return {"roles": sorted(set(all_roles)), "reason": "전체 검토"}
    needed = set(impacted + pending)
    require(needed <= set(all_roles), "검토 역할 확인 필요")
    if not needed and data.get("identical") is not True:
        return {"roles": sorted(set(all_roles)), "reason": "변경 영향 누락"}
    return {"roles": sorted(needed)}


def check_groups(data):
    ids, groups = data["findings"], data["groups"]
    require(strings(ids) and ids and len(set(ids)) == len(ids), "원 지적 ID 확인")
    require(isinstance(groups, dict) and all(strings(v) and v for v in groups.values()), "빈 묶음")
    require(Counter(i for v in groups.values() for i in v) == Counter(ids), "지적 중복 또는 누락")
    return set(ids)


def recheck(data):
    """CP-1. 마스터가 옮긴 구조화된 결론을 대조한다. 자유문·체크박스에서 승인을 추정하지 않는다."""
    ids = check_groups(data)
    target = data["target"]
    require(
        all(isinstance(target[k], str) and target[k].strip() for k in ("repo", "mr", "rules", "evidence")),
        "대상과 근거 필요",
    )
    require(sha(target["base"]) and sha(target["head"]), "전체 SHA 필요")
    record = data.get("record", {})
    eligible = (
        data.get("stage") == "design"
        and data.get("first_review") is True
        and data.get("blockers") == []
        and data.get("unknowns") == []
        and data.get("new_scope") is False
    )
    # 지적 목록이나 묶음이 바뀌어도 이전 결정의 범위가 넓어지지 않게 한다.
    same = all(record.get(k) == data[k] for k in ("target", "findings", "groups"))
    explicit = (
        record.get("human") is True
        and record.get("explicit") is True
        and record.get("reviewer")
        and data.get("author")
        and record["reviewer"] != data["author"]
        and record.get("source")
        and record.get("quote")
    )
    decisions = record.get("decisions", {})
    require(isinstance(decisions, dict) and decisions.keys() <= ids, "등록되지 않은 지적")
    resolved = {i for i in ids if decisions.get(i) == "해소"} if eligible and same and explicit else set()
    return {
        "resolved": sorted(resolved),
        "pending": sorted(ids - resolved),
        "status": "기록 대조 완료" if resolved == ids else "보류",
    }


def independence(data):
    """CP-4. 역할 이름만 다르게 지정하거나 같은 실행을 재활용한 증거를 거른다."""
    rows = [data[k] for k in ("author", "reviewer", "qa")]
    reasons = []
    for key in ("id", "context"):
        values = [row.get(key) for row in rows]
        if not strings(values) or len(set(values)) != 3:
            reasons.append(key)
    if not sha(data["head"]) or any(r.get("head") != data["head"] for r in rows):
        reasons.append("head")
    if any(r.get("isolated") is not True or not r.get("evidence") for r in rows[1:]):
        reasons.append("isolation")
    if data.get("control") is not True:
        reasons.append("control")
    if data.get("screen") is not False and not (data.get("observed") and data.get("capture")):
        reasons.append("screen")
    return {"status": "미확인" if reasons else "근거 일치", "reasons": reasons}


def count(n):
    require(type(n) is int and n >= 0, "음수가 아닌 정수 필요")
    return n


def unique_runs(records):
    # session_id는 재시도 때 재사용될 수 있다. 매번 시작할 때 발급한 ID로 중복을 제거한다.
    seen = {}
    for row in records:
        key = row["id"]
        require(strings([key]) and row["phase"] in ("before", "after"), "실행 식별자·시점 필요")
        require(row["kind"] in ("model", "shell", "main", "preflight"), "실행 종류 필요")
        require(key not in seen or seen[key] == row, "같은 실행 ID에 다른 결과")
        seen[key] = row
    return seen


def budget(data):
    runs = unique_runs(data["runs"])
    batches = [data[k] for k in ("reserved", "next", "remaining")]
    require(all(strings(batch) for batch in batches), "예약·다음·잔여 실행 ID 필요")
    # 한 실행이 예약 목록과 필수 목록에 동시에 보일 수 있다. 시작된 ID는 사용량에만 포함한다.
    require(not (set(data["next"]) & runs.keys()), "이미 시작한 ID를 다시 사용할 수 없음")
    require(len(data["next"]) == len(set(data["next"])), "다음 실행 ID 중복")
    future = set().union(*batches) - runs.keys()
    used = sum(r["phase"] == "after" and r["kind"] == "model" for r in runs.values())
    limit = count(data["limit"])
    total = used + len(future)
    return {
        "used": used,
        "limit": limit,
        "projected": total,
        "future": sorted(future),
        "extra": max(total - limit, 0),
        "status": "보류" if total > limit else "예산 내",
    }


def amount(value):
    n = Decimal(str(value))
    require(n.is_finite() and n >= 0, "금액 확인 필요")
    return n


def display(value):
    return str(value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def claude(result):
    """Claude Code 완료 레코드의 표시값만 사용한다. 추론량은 출력에 이미 포함된다."""
    require(result.get("type") == "result", "완료 레코드 필요")
    models = list(result.get("modelUsage", {}).values())
    totals = {}
    for k in ("inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens"):
        totals[k] = sum(count(m[k]) for m in models) if models and all(k in m for m in models) else None
    return {**totals, "turns": result.get("num_turns"), "usd": result.get("total_cost_usd")}


def subtotal(rows):
    values = [amount(r["usd"]) for r in rows if r.get("usd") is not None]
    metrics = {}
    for k in (
        "turns",
        "inputTokens",
        "cacheCreationInputTokens",
        "cacheReadInputTokens",
        "outputTokens",
        "duration_ms",
    ):
        provided = [count(r[k]) for r in rows if r.get(k) is not None]
        metrics[k] = {"known": len(provided), "sum": sum(provided) if provided else None}
    return {
        "count": len(rows),
        "known_usd": len(values),
        "subtotal_usd": display(sum(values)) if values else None,
        "metrics": metrics,
    }


def usage(data):
    groups = {}
    for run in unique_runs(data["runs"]).values():
        key = run["phase"] if run["kind"] == "model" else run["kind"]
        metrics = claude(run["result"]) if "result" in run else run
        groups.setdefault(key, []).append({**metrics, "duration_ms": run.get("duration_ms")})
    return {k: subtotal(v) for k, v in groups.items()}


def complete_cost(sample):
    # 주 대화와 사전 검토를 포함한 동일 범위의 실측만 총비용으로 비교한다.
    if sample.get("measured") is not True or sample.get("currency") != "USD":
        return None
    fields = [sample.get(k) for k in ("main", "before", "after")]
    if any(not isinstance(v, list) or not v or None in v for v in fields):
        return None
    return sum(amount(x) for field in fields for x in field)


def compare(data):
    # 가정에 따른 부분합은 실측 절감 판정이나 누락된 금액을 보충하는 데 쓰지 않는다.
    result = measured_comparison(data)
    if "estimate" in data:
        rows = data["estimate"]["runs"]
        excluded = data["estimate"]["exclude"]
        require(strings(excluded) and set(excluded) <= unique_runs(rows).keys(), "제외 실행 확인")
        kept = [row for row in rows if row["id"] not in excluded]
        result["estimate"] = {
            "sample_usd": usage({"runs": rows})["after"]["subtotal_usd"],
            "estimated_usd": usage({"runs": kept})["after"]["subtotal_usd"] if kept else None,
        }
    return result


def measured_comparison(data):
    old, new = data["baseline"], data["current"]
    if any(not old.get(k) or old[k] != new.get(k) for k in ("change", "tests")):
        return {"status": "비교 불가"}
    require(isinstance(old["tests"], list) and isinstance(new["tests"], list), "시험 목록 확인")
    require(strings(old["defects"]) and strings(new["defects"]), "결함 목록 확인")
    if not set(old["defects"]) <= set(new["defects"]):
        return {"status": "비교 불가"}
    a, b = complete_cost(old), complete_cost(new)
    if a is None or b is None:
        return {"status": "미확인"}
    delta = a - b
    return {
        "status": "절감" if delta > 0 else ("동일" if delta == 0 else "증가"),
        "saved_usd": display(delta),
        "duration_ms": [old.get("duration_ms"), new.get("duration_ms")],
        "retries": [old.get("retries"), new.get("retries")],
    }


def transfer(data):
    keys = ("finding", "contract", "failure", "paths", "source")
    full, reduced = data["full"], data["reduced"]
    if any(not full.get(k) or full[k] != reduced.get(k) for k in keys) or data.get("missed") is not False:
        return {"status": "비교 불가"}

    def size(bundle):
        return sum(len(x.encode("utf-8")) for x in bundle.values())

    extra = sum(len(s.encode("utf-8")) for s in data["reread"])
    return {
        "before_bytes": size(full),
        "after_bytes": size(reduced) + extra,
        "tokens": data.get("tokens"),
        "cost": compare(data) if "baseline" in data else {"status": "미확인"},
    }


ACTIONS = {
    "scope": scope,
    "reviewers": reviewers,
    "recheck": recheck,
    "independence": independence,
    "budget": budget,
    "usage": usage,
    "compare": compare,
    "transfer": transfer,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=ACTIONS)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = ACTIONS[args.action](json.loads(args.input.read_text(encoding="utf-8"), parse_float=Decimal))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as exc:
        print(f"미확인 ({type(exc).__name__}) 입력과 원본 기록을 대조하세요.", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, default=str))
    return int(result.get("status") in ("보류", "미확인", "비교 불가"))


if __name__ == "__main__":
    sys.exit(main())
