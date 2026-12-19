#!/usr/bin/env python3
"""계획 도구 명령 입구."""

from __future__ import annotations

import argparse
import sys

if __package__:
    from . import config, planfile
else:
    import config
    import planfile


COMMANDS = {
    "check": planfile.check,
    "diff": planfile.diff,
    "gitlab": __import__(f"{__package__}.gitlab_cmd" if __package__ else "gitlab_cmd", fromlist=["run"]).run,
    "pm-link": __import__(f"{__package__}.pmlink" if __package__ else "pmlink", fromlist=["run"]).run,
    "takeover": __import__(f"{__package__}.takeover" if __package__ else "takeover", fromlist=["run"]).run,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="계획 파일 도구")
    parser.add_argument("--config", help="과제 설정 파일")
    parser.add_argument("command", choices=COMMANDS)
    # 하위 명령마다 인자와 승인 조건이 다르므로 명령 이름 뒤의 옵션은 해당 파서에 그대로 넘긴다.
    parser.add_argument("args", nargs=argparse.REMAINDER, metavar="…")
    args = parser.parse_args(argv)
    try:
        return COMMANDS[args.command](args.args, config_path=args.config)
    except config.ConfigError as error:
        print(error)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
