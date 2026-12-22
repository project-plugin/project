"""사람이 요청한 마일스톤별 결정 이력만 기존 Markdown 노트 끝에 추가한다."""

from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import html
import json
from pathlib import Path
import re
import sys
import os
import tempfile


def require(value, reason):
    if not value:
        raise ValueError(reason)


def plain(value):
    # 채팅에 있던 링크·HTML·Obsidian 임베드가 노트에 자동으로 삽입되지 않게 한다.
    require(isinstance(value, str) and value.strip() and len(value) <= 500, "짧은 결정 근거 필요")
    text = html.escape(" ".join(value.split()))
    return re.sub(r"([\\`*_{}\[\]()#+!|~])", r"\\\1", text)


def identity(row):
    # 동일 번호라도 프로젝트나 원본 응답이 다르면 다른 결정이다.
    keys = ("host", "repo", "milestone", "type", "number", "decision", "source")
    values = [row[k] for k in keys]
    require(all(isinstance(x, str) and x.strip() for x in values), "식별 정보 누락")
    return hashlib.sha256(json.dumps(values, ensure_ascii=False).encode()).hexdigest()


def url(row):
    require(re.fullmatch(r"[A-Za-z0-9.-]+", row["host"]), "호스트 확인")
    parts = row["repo"].split("/")
    require(len(parts) >= 2 and all(re.fullmatch(r"[\w-][\w.-]*", p) for p in parts), "저장소 확인")
    require(
        row["type"] in ("issues", "merge_requests") and re.fullmatch("[1-9][0-9]*", row["number"]),
        "이슈 또는 MR 확인",
    )
    require(re.fullmatch("[0-9a-f]{40}", row["head"]), "결정 당시의 전체 SHA 필요")
    return f"https://{row['host']}/{row['repo']}/-"


def section(row, previous, recorded):
    base = url(row)
    key = identity(row)
    parent = f"[이전 결정](#decision-{previous})" if previous else "해당 없음"
    fields = [("질문", "question"), ("응답", "answer"), ("적용 범위", "scope"), ("결과", "result")]
    data = [f"- {title}　{plain(row[k])}" for title, k in fields]
    return "\n".join(
        [
            f'<a id="decision-{key}"></a>',
            f"### {plain(row['decision'])} · {plain(row['date'])}",
            "",
            *data,
            f"- 이전 결정　{parent}",
            f"- 근거　[{plain(row['repo'])} {row['type']} {row['number']}]({base}/{row['type']}/{row['number']})"
            f" · [{row['head'][:8]}]({base}/commit/{row['head']})",
            f"- 기록 시각　{recorded}",
            "",
        ]
    )


def render(existing, data):
    # CP-32. 현재 읽기 권한과 독자 범위는 호출자가 기록 직전에 별도로 재확인한다.
    if not (data.get("requested") is True and data.get("approved") is True):
        return existing
    recorded = data["recorded"]
    require(datetime.fromisoformat(recorded).tzinfo, "기록 시각의 시간대 필요")
    require(data["events"], "결정 목록 필요")
    text = existing
    for row in data["events"]:
        require(row.get("readable") is True and row.get("audience_ok") is True, "권한 확인 필요")
        require(row.get("current") is True, "근거 만료 또는 상태 미확인")
        text = append_event(text, row, recorded)
    return text


def append_event(text, row, recorded):
    key = identity(row)
    milestone = plain(row["milestone"])
    marker = f"<!-- decision-log {hashlib.sha256(milestone.encode()).hexdigest()} -->"
    if "<!-- decision-log " not in text:
        text = text.rstrip() + f"\n\n{marker}\n## {milestone} 결정 이력\n"
    require(marker in text, "마일스톤이 다른 노트")
    if f'<a id="decision-{key}"></a>' in text:
        return text
    parent = row.get("previous")
    if parent:
        require(
            re.fullmatch("[0-9a-f]{64}", parent) and f'<a id="decision-{parent}"></a>' in text,
            "이전 결정 없음",
        )
    return text.rstrip() + "\n\n" + section(row, parent, recorded)


def update(note, data):
    # 기존 frontmatter와 직접 작성한 문단을 보존한다. 모든 입력을 검증한 뒤 한 번만 쓴다.
    require(not note.is_symlink() and note.is_file() and note.suffix == ".md", "기존 Markdown 노트 필요")
    before = note.read_bytes()
    result = render(before.decode("utf-8"), data).encode()
    if result == before:
        return False
    # 교체 직전까지 원본을 유지한다. 실패하면 임시 파일만 정리한다.
    with tempfile.NamedTemporaryFile(dir=note.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            out.write(result)
            out.close()
            tmp.chmod(note.stat().st_mode & 0o777)
            require(note.read_bytes() == before, "편집 중인 노트")
            os.replace(tmp, note)
        finally:
            tmp.unlink(missing_ok=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--note", type=Path, required=True)
    parser.add_argument("--apply", action="store_true", help="명시적으로 승인된 노트에만 반영")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        if args.apply:
            print("기록 완료" if update(args.note, data) else "변경 없음")
        else:
            before = args.note.read_text(encoding="utf-8")
            print("기록 가능" if render(before, data) != before else "변경 없음")
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        print("보류. 근거·권한·노트와 입력 형식을 확인하세요.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
