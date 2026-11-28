# 병렬

원장 하나 안의 기능 여럿, 같은 저장소의 issue 여럿, 쌓인 branch(아래 issue head에서 위 issue를 시작)를 함께 돌리는 규칙이다. 계약이 걸린 저장소 사이는 이 절 밖이다(2단계 6번).

- **동시 구현 상한:** 워크 패키지 전체에서 원장 일감 표 `단계`가 `3`인 행 2개(`추정`, [승격 대기](backlog.md)).
- **`depends_on`:** 저장소 issue `## 실행`에 `depends_on: <저장소 이름>#<번호>[, …]` 또는 `depends_on: 없음`. 쌓으면 위 issue에 아래 issue를 적는다. 원장 일감 표 칸도 같은 값이고 merge 순서는 그 위상 순서(아래 먼저)다. 쌓는 의존은 하나만, 나머지는 merge된 뒤 시작한다.
- **경로 겹침 (2단계):** 같은 저장소 issue끼리 `paths`를 짝마다 비교해 원장 `겹침:` 줄에 적는다. `paths` 항목은 파일이나 디렉터리(끝 `/`) 경로이고 glob은 쓰지 않으며 앞의 `./`는 없는 것으로 본다. 두 항목이 같거나 한쪽이 디렉터리이고 다른 쪽이 그 아래 경로면 겹친다. 공용 파일(`verify.py`, lock 파일, `README.md` 등)도 같다. 겹치면 `depends_on`으로 쌓거나 차례로 하고 따로 동시에 구현하지 않는다.
- **쌓인 branch (3·4단계):** 위 branch는 아래 issue의 현재 head에서 만들고 아래 head가 바뀌면 들여온다(head 변경). 4단계 리뷰 diff는 `depends_on` head가 이 head의 조상(`git merge-base --is-ancestor`)이고 아래 MR이 merge 전이면 `git diff <depends_on head>..<head>`, 아니면 `merge-base(origin/<default_branch>, head)..head`다. 같은 기준의 `git diff --name-only`가 모두 `paths` 안인지 보고 원장에 적는다(밖이면 3단계 `paths` 밖 규칙, 겹침 다시 판정).
- **merge (8단계):** 첫 문서 MR → `depends_on` 순서 → 두 번째 문서 MR → 세 번째 문서 MR. 워크 패키지 MR은 모두 merge commit으로 merge한다. 쌓인 MR은 Draft 게이트의 갈음 줄로 판정 head를 채운다.
- **merge 뒤 검증:** merge마다 마스터가 merge commit worktree에서 실행자에게 `verify`와 AC ID 검사(merge된 MR이 닫은 issue마다)를 돌리게 하고 원장 `### merge 뒤 검증` 표에 적는다. 실패하면 되돌리지 않고 bugfix 일감을 만들어 사용자에게 올린다.
- **아래만 merge:** 위 MR이 아래 merge(`merged_at`, 재판정 뒤에는 마지막 재판정 날) 뒤 7일(`추정`) 넘게 merge되지 않거나 위 기능이 QA 반려 상한에 닿으면, 아래 MR이 닫은 issue의 AC 행을 그때 `default_branch` head에서 다시 판정하고(6단계 측정, 7단계 시나리오) head 칸에 새 head를 덧붙인다. 마스터는 단계 보고마다, 그리고 위 MR Draft 게이트 전에 원장 `아래만 merge:` 줄의 날짜를 본다.
