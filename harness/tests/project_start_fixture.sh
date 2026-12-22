#!/usr/bin/env bash
# 수락 시험 준비 도구 (F-PL-24·F-PL-26 project-start QA). Git Bash·macOS·Linux bash에서 같다.
#   bash project_start_fixture.sh push|start <X>   # 새 <X>에 합성 과제와 env.sh를 만든다
#   bash project_start_fixture.sh check <X>        # 격리 자체 점검: `isolated`와 exit 0, 아니면 미확인과 exit 1
# 실제 저장소·원격·사용자 설정은 건드리지 않는다. 자세한 내용은 같은 폴더 project_start_fixture.py 머리말.
set -u
here=$(cd "$(dirname "$0")" && pwd)
mode=${1:-}
x=${2:-}
if [ -z "$mode" ] || [ -z "$x" ]; then
  echo "사용: bash project_start_fixture.sh push|start|check <X>" >&2
  exit 2
fi
case "$mode" in
  push|start)
    sh "$here/../py" -B "$here/project_start_fixture.py" "$mode" "$x" || exit 1
    # PATH는 셸 표기(Git Bash는 /c/…)로 붙여야 콜론 구분이 깨지지 않는다.
    bin=$(cd "$x/bin" && pwd)
    printf "export PATH='%s':\"\$PATH\"\n" "$bin" >> "$x/env.sh"
    ;;
  check)
    if [ ! -f "$x/env.sh" ]; then
      echo "미확인: $x/env.sh 없음"
      exit 1
    fi
    # shellcheck disable=SC1091
    . "$x/env.sh"
    exec sh "$here/../py" -B "$here/project_start_fixture.py" check "$x"
    ;;
  *)
    echo "사용: bash project_start_fixture.sh push|start|check <X>" >&2
    exit 2
    ;;
esac
