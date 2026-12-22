"""승인한 고정 명령 1회 실행 또는 저장한 증거 대조. 깨끗한 별도 Git 작업 트리에서 사용한다."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import tomllib


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def utc():
    return datetime.now(timezone.utc).isoformat()


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True, encoding="utf-8").strip()


def clean_head(root, expected):
    check(re.fullmatch("[0-9a-f]{40}", expected), "전체 커밋 SHA 필요")
    check(Path(git(root, "rev-parse", "--show-toplevel")).resolve() == root, "저장소 루트 필요")
    head = git(root, "rev-parse", "HEAD")
    check(head == expected, "판정 head 변경")
    check(not git(root, "status", "--porcelain", "--ignored", "-uall"), "작업 트리 오염")
    return head


def inputs(args):
    # CP-4. 이슈의 내용은 AC 검사에만 쓴다. 실행할 코드는 승인한 설정의 명령 한 줄뿐이다.
    config = tomllib.loads(args.config.read_text(encoding="utf-8"))
    command = config["verify"][args.repo]
    check(isinstance(command, str) and command.strip(), "검수 명령 누락")
    check(command == args.approved.read_text(encoding="utf-8").rstrip("\r\n"), "승인한 명령과 다름")
    check(math.isfinite(args.timeout) and 0 < args.timeout <= sys.maxsize / 1e9, "유한한 실행 제한 필요")
    issues = [digest(p) for p in args.issue]
    check(issues and len(issues) == len(set(issues)), "이슈 사본 누락 또는 중복")
    return {
        "repo": args.repo,
        "head": args.head,
        "command": command,
        "timeout": args.timeout,
        "config": digest(args.config),
        "issues": issues,
        "ac_checker": digest(Path(__file__).with_name("ac_ids.py")),
    }


def execute(cmd, root, log, deadline):
    left = deadline - time.monotonic()
    check(left > 0, "시간 초과")
    # Bash가 시작한 자식도 같은 그룹에서 중단한다. 자동 재시도는 하지 않는다.
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    with log.open("xb") as stream:
        with subprocess.Popen(
            cmd,
            cwd=root,
            stdout=stream,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            env=env,
            start_new_session=True,
        ) as proc:
            try:
                result = proc.wait(timeout=left)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
                raise ValueError("시간 초과") from None
    check(time.monotonic() < deadline, "시간 초과")
    return {"exit": result, "sha256": digest(log)}


def verdict(expected, results):
    # 실패와 근거 부족을 구분한다. 판정자가 원출력을 확인할 때까지 QA는 별도다.
    verify = results["verify.log"]["exit"]
    if verify:
        return 2 if verify < 0 or verify in (5, 126, 127) else 1
    codes = []
    for i in range(len(expected["issues"])):
        name = f"ac-{i}.log"
        codes.append(results[name]["exit"])
    if any(c not in (0, 1) for c in codes):
        return 2
    return int(any(codes))


def inspect(args, expected):
    proof = json.loads((args.out / "evidence.json").read_text(encoding="utf-8"))
    check(proof["inputs"] == expected, "검수 입력 변경")
    check(proof["start"] and proof["end"] and proof["end_head"] == expected["head"], "실행 증거 누락")
    results = proof["results"]
    names = {"verify.log"}
    if results["verify.log"]["exit"] == 0:
        names.update(f"ac-{i}.log" for i in range(len(expected["issues"])))
    check(set(results) == names, "필수 출력 목록 불일치")
    for name in names:
        log = args.out / name
        check(
            not log.is_symlink() and log.stat().st_size and digest(log) == results[name]["sha256"],
            "원출력 누락 또는 변경",
        )
        check(type(results[name]["exit"]) is int, "종료 코드 누락")
    return verdict(expected, results)


def run(args, expected):
    check(os.name == "posix", "Bash와 POSIX 작업 트리 필요. Windows에서는 WSL을 사용하세요")
    check(not args.out.is_relative_to(args.root), "증거는 작업 트리 밖에 저장하세요")
    args.out.mkdir(parents=True, exist_ok=False)
    results = {}
    proof = {"start": utc(), "inputs": expected, "results": results}
    deadline = time.monotonic() + args.timeout
    try:
        check_ac = Path(__file__).resolve().with_name("ac_ids.py")
        log = args.out / "verify.log"
        results[log.name] = execute(
            ["bash", "-o", "pipefail", "-c", expected["command"]], args.root, log, deadline
        )
        if not results[log.name]["exit"]:
            for i, issue in enumerate(args.issue):
                name = f"ac-{i}.log"
                cmd = [
                    sys.executable,
                    "-B",
                    str(check_ac),
                    "--issue",
                    str(issue.resolve()),
                    "--verify-log",
                    str(log),
                ]
                results[name] = execute(cmd, args.root, args.out / name, deadline)
        check(inputs(args) == expected, "실행 중 검수 입력 변경")
        proof["end_head"] = clean_head(args.root, args.head)
    finally:
        proof["end"] = utc()
        (args.out / "evidence.json").write_text(
            json.dumps(proof, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return inspect(args, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "out", "config", "approved"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--head", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--timeout", required=True, type=float)
    parser.add_argument("--issue", required=True, action="append", type=Path)
    parser.add_argument("--inspect", action="store_true", help="명령을 다시 실행하지 않고 대조")
    args = parser.parse_args()
    try:
        args.root, args.out = args.root.resolve(), args.out.resolve()
        clean_head(args.root, args.head)
        expected = inputs(args)
        code = (inspect if args.inspect else run)(args, expected)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError, OverflowError) as exc:
        print("미확인", exc, file=sys.stderr)
        return 2
    print(("실행 증거 충족", "실패", "미확인")[code], args.out)
    return code


if __name__ == "__main__":
    sys.exit(main())
