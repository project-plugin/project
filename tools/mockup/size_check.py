"""파일 크기가 과제 설정의 [data] max_file_mb 안인지 본다. 표준 라이브러리만 쓴다.

사용: python size_check.py <파일>
종료 코드: 0 같거나 작음(또는 비교 안 함), 1 넘음, 2 파일을 못 읽음.
설정은 하네스와 같이 찾는다: `git config project.config`, 없으면 저장소 폴더의 옆 ../docs/project.toml.
커밋 때 pre-commit이 같은 키로 막으므로 시안 도구 끝에서 미리 본다.
"""
import pathlib
import subprocess
import sys

try:
    import tomllib
except ImportError:  # Python 3.11 미만
    tomllib = None

# Windows 기본 콘솔 인코딩(cp949)에서 한글이 깨지지 않게 한다.
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")


def _git(*args):
    try:
        done = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def find_config():
    """과제 설정 경로를 돌려준다. 못 찾으면 None."""
    configured = _git("config", "--get", "project.config")
    candidates = [pathlib.Path(configured)] if configured else []
    root = pathlib.Path(_git("rev-parse", "--show-toplevel") or ".").resolve()
    candidates.append(root.parent / "docs" / "project.toml")
    return next((p for p in candidates if p.is_file()), None)


def max_bytes():
    """(상한 바이트, 비교 안 하는 이유). 상한이 없으면 바이트는 None."""
    if tomllib is None:
        return None, "Python 3.11 이상이 아니라 과제 설정을 읽지 못했습니다"
    path = find_config()
    if path is None:
        return None, "과제 설정(project.toml)을 찾지 못했습니다"
    try:
        with path.open("rb") as f:
            value = tomllib.load(f).get("data", {}).get("max_file_mb")
        limit = int(float(value) * 1024 * 1024) if value is not None else 0
    except (OSError, ValueError, TypeError, tomllib.TOMLDecodeError):
        return None, f"과제 설정 {path}에서 [data] max_file_mb를 읽지 못했습니다"
    return (limit or None), f"과제 설정 {path}에 [data] max_file_mb가 없거나 0입니다"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        size = pathlib.Path(argv[0]).stat().st_size
    except OSError as e:
        print(f"파일을 읽지 못했습니다: {argv[0]} ({e.strerror or e})", file=sys.stderr)
        return 2
    limit, reason = max_bytes()
    if limit is None:
        print(f"크기 비교 안 함: {reason}")
        return 0
    if size > limit:
        print(
            f"파일이 큽니다: {argv[0]} ({size}바이트 > {limit}바이트). "
            "deck.json의 화면 수를 줄이거나 시안 버전을 나눈다."
        )
        return 1
    print(f"크기 확인 통과: {argv[0]} ({size}바이트 <= {limit}바이트)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
