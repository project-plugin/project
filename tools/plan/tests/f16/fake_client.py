"""가짜 glab·security. 요청 로그에 토큰 값은 담지 않는다."""

import argparse
import json
import os
import sys
from pathlib import Path

from __init__ import HOST, ISSUES, MILESTONES, PROJECT, TOKEN, milestone


def log(call):
    with Path(os.environ["PLAN_TEST_CALLS"]).open("a", encoding="utf-8") as stream:
        print(json.dumps(call, ensure_ascii=False), file=stream)


def security(state, args):
    assert args[:2] == ["find-generic-password", "-s"] and args[3:] == ["-w"]
    log({"security_item": args[2]})
    mode = state.get("security", "ok")
    if mode == "failed":
        print(TOKEN, file=sys.stderr)
        return 1
    print(TOKEN if mode == "ok" else " ")
    return 0


def response(rows, paginated):
    assert paginated
    print(json.dumps(rows[:2], ensure_ascii=False))
    if len(rows) > 2:
        print(json.dumps(rows[2:], ensure_ascii=False))


def get(state, path, query, paginated):
    if path == PROJECT:
        assert not paginated and not query
        print(json.dumps({"default_branch": "main"}))
    elif path == MILESTONES:
        assert query == "state=all&per_page=100"
        response(state["milestones"], paginated)
    elif path == ISSUES:
        assert query == "labels=ledger&state=all&per_page=100"
        response(state["ledgers"], paginated)
    else:
        assert path.startswith(ISSUES + "/") and not query and not paginated
        row = next(row.copy() for row in state["ledgers"] if row["iid"] == int(path.split("/")[-1]))
        for override in state.get("issue_get_overrides", []):
            if override["iid"] == row["iid"] and override["after_put"] == state.get("issue_put", False):
                row["description"] = override["description"]
        print(json.dumps(row, ensure_ascii=False))


def put(state, path, fields):
    target = int(path.split("/")[-1])
    if path.startswith(MILESTONES + "/"):
        row = next(row for row in state["milestones"] if row["id"] == target)
        if fields == {"state_event": "close"}:
            row["state"] = "closed"
        else:
            assert fields.keys() == {"start_date", "due_date"}
            row.update(fields)
    else:
        assert path.startswith(ISSUES + "/") and fields.keys() == {"description"}
        row = next(row for row in state["ledgers"] if row["iid"] == target)
        row.update(fields)
        state["issue_put"] = True
    return row


def write(state, file, method, path, fields):
    if method == "POST":
        assert path == MILESTONES and fields.keys() == {"title", "start_date", "due_date", "description"}
        new_id = max((row["id"] for row in state["milestones"]), default=200) + 1
        row = milestone(fields["title"], id=new_id, start=fields["start_date"], due=fields["due_date"])
        row["description"] = fields["description"]
        state["milestones"].append(row)
    else:
        assert method == "PUT"
        row = put(state, path, fields)
    file.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(row, ensure_ascii=False))


def failure(state, method, path, fields):
    for rule in state.get("fail", []):
        if method == rule["method"] and path == rule["path"] and rule.get("title") in (None, fields.get("title")):
            print(f"glab: 합성 실패 {TOKEN} (HTTP {rule['status']})", file=sys.stderr)
            return True
    return False


def glab(state, file, argv):
    parser = argparse.ArgumentParser()
    parser.add_argument("api", choices=["api"])
    parser.add_argument("--hostname", choices=[HOST], required=True)
    parser.add_argument("-X", default="GET")
    parser.add_argument("resource")
    parser.add_argument("--paginate", action="store_true")
    parser.add_argument("-f", action="append", default=[])
    args = parser.parse_args(argv)
    path, _, query = args.resource.partition("?")
    fields = dict(field.split("=", 1) for field in args.f)
    token = os.getenv("GITLAB_TOKEN")
    log({"method": args.X, "resource": args.resource, "fields": fields, "paginate": args.paginate,
         "token_set": token is not None, "token_matches": token == TOKEN})
    if failure(state, args.X, path, fields):
        return 1
    if args.X == "GET":
        get(state, path, query, args.paginate)
    else:
        write(state, file, args.X, path, fields)
    return 0


if __name__ == "__main__":
    state_file = Path(os.environ["PLAN_TEST_STATE"])
    fixture = json.loads(state_file.read_text(encoding="utf-8"))
    program = Path(sys.argv[1]).name
    raise SystemExit(
        security(fixture, sys.argv[2:]) if program == "security" else glab(fixture, state_file, sys.argv[2:])
    )
