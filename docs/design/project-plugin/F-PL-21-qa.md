# F-PL-21 QA 시나리오

- 분량 예외: 17000자, 사용자 2026-11-30 "예외 승인"
- 상태: `draft` (r6)
- AC 원문 [F-PL-21.md](F-PL-21.md) 5절. 공통 규칙·B0·Bs는 [F-PL-23-qa.md](F-PL-23-qa.md). `X=$RUN/qa/f21`, `Y=$WS/.runs/project-management-<I>`(경로를 `$X/Y`에).
- **GitLab 쓰기는 모두 `마스터:`**, 본문은 파일로([Git 절차](../../../rules/git-workflow.md) 7절). 대상은 project-management 합성 issue·MR 하나(D5), merge하지 않고 닫는다.
- 외부 도구 출력 줄은 명세 5.1이 원본.

## 블록

B1:
```bash
. $RUN/qa/fn.sh; X=$Q/f21; mkdir -p $X; F=milestone/short-path.md; gs(){ git -C $P grep -c -F -e "$2" $1 -- . | awk -F: '{s+=$NF} END{print s+0}'; }
{ hdr; for w in '고치기 전' 'QA 역할' 실행자 '코드 리뷰' '리뷰어 등급' '격리 호출' '## merge 전 QA (짧은 경로)' Draft hotfix --short-path; do printf '%s=%s;' "$w" $(g $H $F "$w"); done; echo
git -C $P cat-file -e $H:$F; echo "head_file=$?"; git -C $P cat-file -e $BC:$F 2>/dev/null; echo "base_file=$?"
echo "gw5=$(sec $H rules/git-workflow.md '## 5.' | grep -cF 'short-path.md') mr=$(g $H milestone/README.md short-path.md) in0=$(g $H milestone/stages/0-intake.md hotfix) st=$(git -C $P show $H:STRUCTURE.md | grep '^L2' | grep -cF '짧은 경로')"
for r in $H $BC; do echo "${r:0:7} iso=$(g $r council/isolation.md '짧은 경로')"; done; echo "fable=$(gs $H Fable) ctl_cr=$(gs $H 리뷰어)"; } > $X/S1.txt 2>&1
```

B2: `{ . $RUN/qa/fn.sh; X=$Q/f21; hdr; cat $Q/verify.exit; ac f_pl_21; } > $X/S2.txt 2>&1`

B3 마스터 (3.2 순서):
1. 합성 issue(`[QA 합성] 짧은 경로 시험 plugin-0-9-0`, 라벨 `bugfix`, 담당자). iid → `$Y/I`.
2. QA 역할(쓰기 도구 하위 에이전트, `qa`)에 issue 본문과 [F-PL-20](F-PL-20.md) 3.3·3.4 링크만 넘겨 `$Y/short.md`(조합 절·`### 로그인` 절도 같은 파일)를 받고 `scenario_ctrl.py` exit 0 뒤 issue 댓글로. 응답 → `$Y/note.json`.
3. 댓글 **뒤에** `fetch`, `git -C $PMU worktree add -b bugfix/<I>-<계정> $WS/.worktrees/project-management<I> origin/<default_branch>`(경로 → `$Y/wt-m.txt`), `.md` 밖 파일에 합성 주석 한 줄 커밋, push, Draft MR(`Closes #<I>`, `remove_source_branch`). iid → `$Y/M`.
4. 실행자: B4.
5. 판정 전 `(cd $P && python3 harness/checks/draft_gate.py --mr project-management!<M> --short-path --out $Y/g1 > $Y/g1.txt 2>&1; echo exit=$? >> $Y/g1.txt)`, MR GET → `$Y/mr-g1.json`.
6. 코드 리뷰(`council-isolated`, 리뷰어 등급, 묶음 `$Y/b-review` = isolation.md 짧은 경로 행, 원문 머리 `리뷰 head:`·`모델:`), 지적 처리 끝까지. QA 판정(`council-isolated`, `$Y/b-qa`). 원문 `$Y/raw/review.md`·`qa.md`, `$Y/raw/jsonl.txt` = `<묶음>\t<jsonl>` 두 줄. 원문은 MR 댓글로.
7. 본문에 3.3 블록, `g1`과 같은 게이트 → `$Y/g2`. 그 뒤 GET: MR → `mr.json`, `issues/<I>/notes?per_page=100` → `notes.json`, `merge_requests/<M>/commits?per_page=100` → `commits.json`, `…/diffs` → `diffs.json`, `glab api -i "projects/<id>/events?action=pushed&sort=asc&per_page=100&page=<k>"`를 `X-Next-Page`가 빌 때까지 → `$Y/ev-<k>.txt`(머리+본문).
8. MR·issue 닫기, 원격 branch 삭제, GET `state=closed`·branch 404 → `$Y/end.txt`. 실행자: `. $RUN/qa/s.sh; WL=$Y/wt-m.txt wl rm`, 그 뒤 `git -C $PMU branch -D bugfix/<I>-<계정>`, `branch_left=$(git -C $PMU branch --list 'bugfix/<I>-*' | wc -l)` → `end.txt`.

B4 (실행자, `Y=$(cat $RUN/qa/f21/Y)`): `mkdir -p $Y/run; X=$Y/run; . $RUN/qa/s.sh; { hdr; us $X/ls-before.txt; wl n; wt <I> <MR head>; } > $Y/run/S4a.txt 2>&1`, `마스터:` 그 worktree `npm install`, 그다음 한 호출 `X=$Y/run; . $RUN/qa/s.sh; { hdr; pw; if up <그 worktree> sp; then <short.md 행 그대로, 화면 명령은 --scenario·--login 모두 $Y/short.md>; dn sp; fi; pc $X; pk; us $X/ls-after.txt; wl rm; } > $Y/run/S4.txt 2>&1`.

B5 (실행자):
```bash
. $RUN/qa/fn.sh; X=$Q/f21; Y=$(cat $X/Y)
{ hdr; python3 - $Y <<'P'
import json,glob,re,sys,datetime as d;Y=sys.argv[1];t=lambda s:d.datetime.fromisoformat(s.replace('Z','+00:00'));j=lambda f:json.load(open(Y+'/'+f))
I=int(open(Y+'/I').read());n=[x for x in j('notes.json') if x['id']==j('note.json')['id']][0];c=j('commits.json');mr=j('mr.json');br=mr['source_branch'];e=[];nx=[]
for f in sorted(glob.glob(Y+'/ev-*.txt'),key=lambda f:int(f.rsplit('-',1)[1][:-4])):
 r=open(f).read();k=r.index('[');nx+=[l.strip() for l in r[:k].splitlines() if l.lower().startswith('x-next-page')];e+=json.loads(r[k:])
p=[t(x['created_at']) for x in e if (x.get('push_data') or {}).get('ref_type')=='branch' and x['push_data'].get('ref')==br];u=t(n['updated_at'])
print('note_iid=%s(I=%d) note_system=%s pages=%d last_next=%r'%(n['noteable_iid'],I,n['system'],len(nx),nx[-1] if nx else None))
print('note_lt_commit=%d push_events=%d note_lt_push=%d'%(u<min(t(x['committed_date']) for x in c),len(p),bool(p) and u<min(p)))
print('non_md=%d'%sum(not(x['old_path'] if x['deleted_file'] else x['new_path']).endswith('.md') for x in j('diffs.json')))
for k in('mr-g1','mr'):print(k,'draft=%s sha=%s'%(j(k+'.json')['draft'],j(k+'.json')['sha']))
L=mr['description'].split('## merge 전 QA (짧은 경로)',1)[-1].split('\n## ')[0].splitlines();g=lambda k:[l[len(k):] for l in L if l.startswith(k)]
print('block_head='+''.join(g('- 판정 head: ')),'block_lines=%d'%sum(l.startswith(('- 판정 head: ','- 시나리오: ','- 실행: ','- 코드 리뷰: ','- QA 판정: ')) for l in L),'review_line='+''.join(g('- 코드 리뷰: ')),'note_links=%d'%sum(bool(re.search(r', #note_\d+$|— #note_\d+$',''.join(g(k)))) for k in('- 코드 리뷰: ','- QA 판정: ')))
P
tail -1 $Y/g1.txt; tail -1 $Y/g2.txt; for k in g1 g2; do echo "${k}_s=$(grep -cE '\(S[1-5]\)$' $Y/$k.txt)"; done; CR=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["description"].split("- 코드 리뷰: ",1)[1].split(", ")[1])' $Y/mr.json); echo "cr_model=$CR"
for k in review qa; do b=$(awk -F'\t' -v k=b-$k 'index($1,k){print $1}' $Y/raw/jsonl.txt); echo "$k hdr=$(head -5 $Y/raw/$k.md | grep -c '격리 호출') path=$(head -5 $Y/raw/$k.md | grep -cF "$b")"; done
grep -m1 '^리뷰 head:' $Y/raw/review.md; echo "rv_model=$(grep -m1 '^모델:' $Y/raw/review.md | grep -cF "$CR")"
cat > $X/op.py <<'P'
import json,sys,os;N=os.path.normpath;b,J=N(sys.argv[1]),sys.argv[2];U={};o=i=r=0;M=set()
for l in open(J,errors='replace'):
 try:x=json.loads(l);m=x.get('message') or {}
 except Exception:continue
 if x.get('type')=='assistant':M.add(m.get('model'))
 for c in m.get('content') if isinstance(m.get('content'),list) else []:
  if isinstance(c,dict) and c.get('type')=='tool_use' and c['name']!='SubagentHandback':U[c['id']]=c
def s(v):return [v] if isinstance(v,str) else sum(map(s,v.values() if isinstance(v,dict) else v),[]) if isinstance(v,(dict,list)) else []
for c in U.values():
 p=[N(v) for v in s(c['input']) if v.startswith('/')]
 if not p:r+=1
 for v in p:
  if v==b or v.startswith(b+'/'):i+=1
  else:o+=1
print('models=%s inside=%d outside=%d unresolved=%d'%(sorted(map(str,M-{None})),i,o,r))
P
while IFS=$'\t' read b j; do python3 $X/op.py "$b" "$j"; done < $Y/raw/jsonl.txt
python3 -c "import json;T=lambda i,n,**a:print(json.dumps({'type':'assistant','message':{'model':'m','content':[{'type':'tool_use','id':i,'name':n,'input':a}]}}))
T(1,'Read',file_path='/q/b/x');T(2,'Read',file_path='/q/bx/y');T(3,'Grep',pattern='z',dir='/etc');T(4,'Grep',pattern='z');T(5,'Bash',command='cat a.txt');T(6,'Read',file_path='/q/b/../bx')" > $X/ctl.jsonl; python3 $X/op.py /q/b $X/ctl.jsonl; cat $Y/end.txt; } > $X/S5.txt 2>&1
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1 | bash: B0, B1 | [양성] 열 낱말 각 ≥1, `head_file=0`, `gw5=1`, `mr=1`, `in0`≥1, `st=1`, head `iso`≥1, `ctl_cr`≥1 | 분량은 F-PL-23-qa | 없음 | f21-S1 |
| 2 | AC1 | B1 | [없음] `base_file`≠0, 기준 판 `iso=0`, `fable=0`. 대조: #1(`ctl_cr`·head `iso`) | | 없음 | f21-S1 |
| 3 | AC2, AC3, AC4 | bash: B2 | [없음 아님] `verify_exit=0`, `_ac2_ _ac3_ _ac4_`, `bad=0` | 테스트가 원본 | 없음 | f21-S2 |
| 4 | AC5 | B3 1~3·7, B5 | [없음 아님] `note_iid` = `I`, `note_system=False`, `last_next='X-Next-Page:'`, `note_lt_commit=1`, `push_events`≥1, `note_lt_push=1`, `non_md`≥1 | `note_lt_*=0`이면 새 issue로, `push_events=0`이면 미확인 | AC1~4 실패 | f21-S5 |
| 5 | AC5 | B3 4, B4 | [없음 아님] `S4.txt` 공통 머리, `proc-match` 둘 `같음`, `listen-foreign` 0, `post_lsof_*=0`, `pw_hits=0`, `pw_decoy: pw_hits=1`, `wt_listed=0`, 시나리오 행마다 결과, 화면이면 `login result=통과` | | #4 실패 | f21-run |
| 6 | AC5 | B3 5, B5 | [양성] `g1` 끝 줄 `exit=1`, `g1_s`≥1, `mr-g1 draft=True` | | #4 실패 | f21-S5 |
| 7 | AC5 | B3 6~7, B5 | [없음 아님] `block_lines=5`, `g2` 끝 줄 `exit=0`, `mr sha` = `block_head`, `review_line` head·`리뷰 head:` 값 = `block_head`, `note_links=2`, `rv_model=1`, review 기록 `models=['<cr_model>']`(`cr_model` = 블록 `<모델>`), 두 원문 `hdr`·`path` ≥1 | 호출 실패·격리 깨짐은 `미확인` | #6 실패 | f21-S5 |
| 8 | AC5 | B5 | [없음] `g2_s=0`. 대조: #6(같은 셈 `g1_s`) | | #7 실패 | f21-S5 |
| 9 | AC5 | B5 `op.py` | [없음] 각 `inside`≥1·`outside=0`·`unresolved=0`. 대조: #10 | `/tmp`·`/private/tmp`로 갈리면 미확인 | #7 실패 | f21-S5 |
| 10 | AC5 | B5 `op.py /q/b ctl.jsonl` | [양성] `inside=1 outside=3 unresolved=2` | | 없음 | f21-S5 |
| 11 | AC5 | B3 8, B5 `end.txt` | [없음 아님] MR·issue `closed`, `merged_at` null, branch GET 404, `wt_listed=0`, `branch_left=0` | | 없음 | f21-S5 |

