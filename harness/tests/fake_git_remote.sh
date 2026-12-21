#!/bin/sh
# 합성 Git HTTPS 전송 대역 (F-PL-24·F-PL-26 project-start 시험·QA). 실제 네트워크를 쓰지 않는다.
#
# 격리한 GIT_EXEC_PATH에 git-remote-https 이름으로 복사해 쓴다. Git이 `git-remote-https <원격> <주소>`로 부르면
# 주소를 FAKE_GIT_MAP(줄마다 "<주소><TAB><로컬 bare 경로>")에서 글자 그대로 찾아 그 bare의 upload-pack·receive-pack에
# 잇는다(원격 도우미 `connect` 기능). 목록 밖 주소는 네트워크로 넘기기 전에 거절한다. 주소 재작성은 쓰지 않는다.
# 호출마다 FAKE_LOG에 "git<TAB>주소<TAB>동작<TAB>결과" 한 줄을 더한다.
# FAKE_MODE 파일의 값: online(기본)·missing(전송은 정상) | offline(모두 실패) | auth(인증 실패)
#   | redirect(리다이렉트 경고를 내고 전송) | break(연결 직후 끊김)
url=$2
scheme=${0##*git-remote-}
mode=$(cat "$FAKE_MODE" 2>/dev/null || echo online)
tab=$(printf '\t')
bare=
if [ "$scheme" = https ] && [ -n "$FAKE_GIT_MAP" ] && [ -f "$FAKE_GIT_MAP" ]; then
  while IFS="$tab" read -r known path; do
    [ "$known" = "$url" ] && bare=$path
  done < "$FAKE_GIT_MAP"
fi
log() { printf 'git\t%s\t%s\t%s\n' "$url" "$1" "$2" >> "$FAKE_LOG"; }

while IFS= read -r line; do
  case "$line" in
    capabilities) printf 'connect\n\n' ;;
    "connect "*)
      service=${line#connect }
      if [ -z "$bare" ]; then
        log "$service" "거절 (허용 목록 밖)"
        echo "fatal: 합성 대역: 허용 목록 밖 주소라 전송하지 않음" >&2; exit 128
      fi
      case "$mode" in
        offline) log "$service" "실패 (offline)"; echo "fatal: unable to access: Could not resolve host" >&2; exit 128 ;;
        auth) log "$service" "실패 (auth)"; echo "fatal: Authentication failed" >&2; exit 128 ;;
        break) log "$service" "끊김 (break)"; printf '\n'; exit 128 ;;
        redirect) log "$service" "리다이렉트 (redirect)"; echo "warning: redirecting to https://elsewhere.invalid/x.git/" >&2 ;;
        *) log "$service" "정상" ;;
      esac
      printf '\n'
      exec git "${service#git-}" "$bare" ;;
    "") exit 0 ;;
    *) exit 1 ;;
  esac
done
