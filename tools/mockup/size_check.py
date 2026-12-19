"""파일 크기가 과제 설정의 [data] max_file_mb 안인지 본다.

사용: python size_check.py <파일>
종료 코드: 0 같거나 작음(또는 비교 안 함), 1 넘음, 2 파일을 못 읽음·설정을 못 읽음·값이 숫자가 아님.
설정 찾기와 MB 환산은 하네스(harness/checks/_config.py)와 같은 코드다: `git config project.config`,
없으면 저장소 옆 ../docs/project.toml. git은 대상 파일이 있는 폴더 기준으로 돈다(커밋할 저장소의 설정).
커밋 때 pre-commit이 같은 키로 막으므로 시안 도구 끝에서 미리 본다.
"""
import pathlib
import sys

sys.dont_write_bytecode = True  # 하네스 폴더에 __pycache__를 남기지 않는다
sys.path.append(str(pathlib.Path(__file__).resolve().parents[2] / "harness" / "checks"))
try:
    import tomllib
    from _config import config_path, max_file_bytes  # stdout을 UTF-8로 맞추는 일도 거기서 한다
except ImportError as e:  # Python 3.11 미만이면 tomllib가 없다. 설정을 읽지 못하므로 exit 2
    print(f"크기 비교 못 함: 설정을 읽는 모듈을 불러오지 못했습니다(Python 3.11 이상 필요): {e}", file=sys.stderr)
    sys.exit(2)


def limit_of(folder):
    """(상한 바이트, 비교 안 하는 이유). 설정이 없거나 키가 없거나 0이면 바이트는 None."""
    path = config_path(folder)
    if path is None:
        return None, "과제 설정(project.toml)을 찾지 못했습니다"
    with path.open("rb") as f:
        # 시안 생성 위치에서 커밋할 때와 같은 용량 기준을 쓰도록 하네스의 단위 변환을 공유한다.
        limit = max_file_bytes(tomllib.load(f).get("data", {}))
    return (limit or None), f"과제 설정 {path}에 [data] max_file_mb가 없거나 0입니다"


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    target = pathlib.Path(argv[0]).resolve()
    try:
        with target.open("rb"):
            size = target.stat().st_size
    except OSError as e:
        print(f"파일을 읽지 못했습니다: {argv[0]} ({e.strerror or e})", file=sys.stderr)
        return 2
    try:
        limit, reason = limit_of(target.parent)
    except (OSError, ValueError, TypeError, tomllib.TOMLDecodeError) as e:
        print(f"과제 설정을 읽지 못했거나 [data] max_file_mb가 숫자가 아닙니다: {e}", file=sys.stderr)
        return 2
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
