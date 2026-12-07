# F-PL-15 QA 시나리오

- 상태: `draft` (7단계: `xq.py` 병합 셀은 `get_column_letter(x.column)`, r4, 리뷰 r3 반영: 빈 셀은 주소 집합 비교(`miss`·`extra`), 뒤바꾼 사본 양성 대조)
- 작성: 2026-11-28, QA 역할(1단계 작성). 입력: [F-PL-15.md](F-PL-15.md) 2~5절, 설계 `1fba9f2`. AC 문장 원본은 명세 5절. 상한 15,000자.
- 공통 규칙·준비 B0(`hdr`·`sig`·`ac`·`[verify] project` 실행)는 [F-PL-14-qa.md](F-PL-14-qa.md) "공통 규칙"을 따른다. `X=$RUN/qa/f15`.
- 값은 모두 합성이다(저장소 픽스처 `tools/wbs/tests/fixtures/`·`tools/plan/tests/fixtures/`). 현우 WBS 엑셀(11/25·11/28 판)·고객 원본은 열지 않는다. GitLab 쓰기·원격 받기는 없다.
- **soffice 필수**(사용자 결정 7절): `soffice`가 없거나 테스트에 `skipped`가 있으면 #1은 실패다(skip 통과 없음). 지원 판은 `LibreOffice 26.8.1.1` 하나(명세 7절). 다른 판이면 #1·#3~#5의 재계산 부분은 `미확인`.
- 오프라인 준비(명세 5절): uv 캐시가 없으면 `마스터:` `uvx --with openpyxl==3.1.5 python -c 'import openpyxl'`(원격 받기) 뒤 B10부터 다시.
- 외부 도구 출력 줄: 테스트 결과 줄은 F-PL-14-qa.md 머리. 재계산 값 줄(`[1, 2, '#NAME?', 23, '#DIV/0!']`)과 출처는 명세 5절. `soffice --version` 줄 `LibreOffice 26.8.1.1 bf6ef2662401c7d6dce671ab4deb26ee0af3a7c1` — 출처: `soffice --version`(macOS, Homebrew `/opt/homebrew/bin/soffice`), 2026-11-28 QA 실행.

## 준비 B10 (bash, B0 다음)

- 재계산은 명세 5절 명령에 `-env:UserInstallation=file://$X/lo`만 더한다(사람이 띄운 LibreOffice 창과 섞이지 않게). 읽기는 QA가 쓰는 `xq.py`(실행 폴더, 저장소 밖)로 한다. 도구 함수는 쓰지 않는다.

```bash
X=$RUN/qa/f15; mkdir -p $X; cd $X
wb(){ (cd $P && uvx --offline --with openpyxl==3.1.5 python tools/wbs/wbs.py build "$@"); echo "exit=$?"; }
rc(){ soffice -env:UserInstallation=file://$X/lo --headless --calc --convert-to xlsx --outdir $2 $1 > /dev/null 2>&1; echo "rc_exit=$?"; }
xq(){ uvx --offline --with openpyxl==3.1.5 python $X/xq.py "$@"; }
cat > $X/xq.py <<'E'
import sys,hashlib,openpyxl; from openpyxl.utils import get_column_letter as CL   # 병합 셀(MergedCell)에는 column_letter가 없음
E={'#DIV/0!','#REF!','#NAME?','#VALUE!','#N/A','#NUM!','#NULL!'};c=sys.argv[1]
def ex(f,v,L,R):   # 명세 3.3 목록 ①② 주소 집합(③은 A·B에 없음)
    import tomllib;L=tomllib.load(open(L,'rb'));R=tomllib.load(open(R,'rb'));lb=L['labels'];rp={r['key'] for r in R['rows'] if r.get('repeat')};S=set()
    w=v[L['sheets']['wbs']];hd=None
    for row in w.iter_rows():
        d={x.value:CL(x.column) for x in row}
        if hd is None and lb['key'] in d: hd=d;continue
        if hd and w[hd[lb['key']]+str(row[0].row)].value in rp: S|={w.title+'!'+hd[lb[k]]+str(row[0].row) for k in ('plan_days','weight','plan_progress')}
    g={};gn={x['name'] for x in R['groups']};m=L['sheets']['master'];cur=None
    G={}
    for r in R['rows']: g.setdefault((r['group'],r['stage']),[]).append(bool(r.get('repeat')));G.setdefault(r['group'],[]).append(bool(r.get('repeat')))
    global g3;g3=sum(all(x) for x in G.values())
    Q=[];C=set()   # 단계 줄(행, 되풀이만인지), 시작·끝 칸 = 어느 단계 줄이든 MINIFS·MAXIFS가 든 칸
    for row in v[m].iter_rows():
        vs=[x.value for x in row];st=[s for s in L['stages'] if s in vs];hi=[s for s in gn if s in vs]
        if hi and not st: cur=hi[0];continue
        if st: n=row[0].row;Q.append((n,all(g.get((hi[0] if hi else cur,st[0]),[False]))));C|={CL(x.column) for x in f[m][n] if isinstance(x.value,str) and ('MINIFS' in x.value or 'MAXIFS' in x.value)}
    return S|{m+'!'+k+str(n) for n,o in Q if o for k in C}
if c in('scan','swap'):
    f=openpyxl.load_workbook(sys.argv[2]);v=openpyxl.load_workbook(sys.argv[3],data_only=True);err=0;act=set();S=ex(f,v,sys.argv[4],sys.argv[5])
    for ws in f.worksheets:
        for row in ws.iter_rows():
            for x in row:
                y=v[ws.title][x.coordinate].value;err+=isinstance(y,str) and y in E
                if isinstance(x.value,str) and x.value.startswith('=') and y is None: act.add(ws.title+'!'+x.coordinate)
    if c=='scan': print('sheets='+'|'.join(f.sheetnames),'err=%d'%err,'exp=%d miss=%d extra=%d g3=%d'%(len(S),len(S-act),len(act-S),g3),'at='+','.join(sorted(S^act)[:4]))
    else:   # 기대 빈 셀 하나에 숫자, 값 있는 수식 셀 하나에 "" (뒤바꾼 사본)
        a=sorted(S)[0];b=sorted(k for k in {w.title+'!'+x.coordinate for w in f.worksheets for row in w.iter_rows() for x in row if isinstance(x.value,str) and x.value.startswith('=')}-act-S)[0]
        for k,val in((a,'=1'),(b,'=""')): s,co=k.split('!');f[s][co].value=val
        f.save(sys.argv[6]);print('swap',a,b)
elif c=='dump':
    w=openpyxl.load_workbook(sys.argv[2]);h=hashlib.sha256()
    for ws in w.worksheets:
        for row in ws.iter_rows():
            for x in row: h.update(repr((ws.title,x.coordinate,x.value,x.number_format,x.fill.fgColor.rgb,x.font.b)).encode())
        h.update(repr((sorted(map(str,ws.merged_cells.ranges)),sorted((k,d.width,d.hidden) for k,d in ws.column_dimensions.items()),sorted(str(r.sqref) for r in ws.conditional_formatting),sorted(str(d.sqref) for d in ws.data_validations.dataValidation))).encode())
    print(h.hexdigest())
elif c=='strip':
    w=openpyxl.load_workbook(sys.argv[2])
    for ws in w.worksheets:
        for row in ws.iter_rows():
            for x in row:
                if isinstance(x.value,str) and '_xlfn.' in x.value: x.value=x.value.replace('_xlfn.','')
    w.save(sys.argv[3])
E
fx(){ python3 -c 'import tomllib,sys
for f in sys.argv[1:]:
 d=tomllib.load(open(f,"rb"))
 if "layout_format" in d: l=d["labels"];print(f,"layout stages=%d"%len(d["stages"]),"|".join(d["sheets"][k] for k in ("master","wbs","progress","holidays")),"st="+"|".join(sorted(l["state"].values())+sorted(l["light"].values())+[l["assumed"]]))
 elif "rows_format" in d: r=d["rows"];print(f,"rows=%d groups=%d repeat=%d segment=%d wp=%d"%(len(r),len(d["groups"]),sum(bool(x.get("repeat")) for x in r),sum("segment" in x for x in r),sum("wp" in x for x in r)))' "$@"; }
ALL=$(git -C $P ls-tree -r --name-only $H tools/wbs/tests/fixtures/ tools/plan/tests/fixtures/ | grep '\.toml$' | sed "s#^#$P/#")
{ echo "LA=$(fx $ALL | awk '/layout stages=6/{print $1}')"; echo "RA=$(fx $ALL | awk '/ rows=40 /{print $1}')"; echo "LB=$(fx $ALL | awk '/layout stages=4/{print $1}')"; echo "RB=$(fx $ALL | awk '/ rows=20 /{print $1}')"
for f in $ALL; do grep -q '^plan_format' $f || continue; s=$(sig $f); case "$s" in *"m=3 x=2 wp=4"*) echo "PA=$f";; *"m=2 x=0 wp=3"*) echo "PB=$f";; esac; done; } > $X/ab.env
```

## 블록

B1·B2:
```bash
{ hdr; cat $RUN/qa/verify.exit; ac f_pl_15; } > $X/S1.txt 2>&1
{ hdr; soffice --version; uvx --offline --with openpyxl==3.1.5 python -c 'import openpyxl;print(openpyxl.__version__)'; fx $ALL; cat $X/ab.env; } > $X/S2.txt 2>&1
```

B3 (A·B 각각: 두 번 만들기 → 재계산 → 덤프 → `--previous` 뒤 sha):
```bash
. $X/ab.env; BD=2031-03-03
{ hdr; for s in A B; do eval "p=\$P$s l=\$L$s r=\$R$s"; o=$X/o$s; rm -rf $o; mkdir -p $o; echo "== $s"
wb --plan $p --layout $l --rows $r --out $o --base-date $BD; wb --plan $p --layout $l --rows $r --out $o --base-date $BD; ls $o | tr '\n' ' '; echo
f1=$(ls $o/*-r1.xlsx); f2=$(ls $o/*-r2.xlsx); rc $f1 $o/rc; xq scan $f1 $o/rc/$(basename $f1) $l $r
echo "dump_same=$([ "$(xq dump $f1)" = "$(xq dump $f2)" ] && echo 1 || echo 0)"
s0=$(shasum -a 256 $f1 | cut -c1-64); wb --plan $p --layout $l --rows $r --out $o --base-date $BD --previous $f1 | tail -1; echo "prev_same=$([ "$s0" = "$(shasum -a 256 $f1 | cut -c1-64)" ] && echo 1 || echo 0)"; done; } > $X/S3.txt 2>&1
```

B4 (대조: A r1에서 `_xlfn.`을 뺀 사본):
```bash
. $X/ab.env; f=$(ls $X/oA/*-r1.xlsx); { hdr; xq strip $f $X/ns.xlsx; rc $X/ns.xlsx $X/rcn; xq scan $X/ns.xlsx $X/rcn/ns.xlsx $LA $RA
xq swap $f $X/oA/rc/$(basename $f) $LA $RA $X/sw.xlsx; rc $X/sw.xlsx $X/rcs; xq scan $X/sw.xlsx $X/rcs/sw.xlsx $LA $RA; } > $X/S4.txt 2>&1
```

B5 (A 틀의 시트·단계·절 이름 목록으로 엔진 grep):
```bash
. $X/ab.env; python3 -c 'import tomllib,sys;d=tomllib.load(open(sys.argv[1],"rb"));l=d["labels"];[print(x) for x in list(d["sheets"].values())+d["stages"]+list(d["sections"].values())+list(l["state"].values())+list(l["light"].values())+[l["assumed"]]]' $LA > $X/names.txt
{ hdr; echo "names=$(grep -c . $X/names.txt)"; echo "tool=$(git -C $P grep -n -F -f $X/names.txt $H -- tools/wbs ':!tools/wbs/tests/fixtures' | wc -l | tr -d ' ')"
echo "with_fixtures=$(git -C $P grep -n -F -f $X/names.txt $H -- tools/wbs | wc -l | tr -d ' ')"; } > $X/S5.txt 2>&1
```

B6 (A 활동 행에 없는 과제 행 하나를 더한 사본, 출력 폴더 없음):
```bash
. $X/ab.env; python3 - $RA $LA $X/bad.toml <<'E'
import sys,tomllib
t=open(sys.argv[1]).read();s=tomllib.load(open(sys.argv[2],'rb'))['stages'][0]
t+='\n[[rows]]\nkey = "qa-bad-1"\ngroup = "없는-과제-qa"\nstage = "%s"\nactivity = "합성"\nowner = "합성"\nstart = "2031-03-03"\nend = "2031-03-07"\n'%s
open(sys.argv[3],'w').write(t)
E
rm -rf $X/o9; mkdir -p $X/o9
{ hdr; wb --plan $PA --layout $LA --rows $X/bad.toml --out $X/o9 --base-date 2031-03-03; echo "files=$(ls $X/o9 | wc -l | tr -d ' ')"
wb --plan $PA --layout $LA --rows $RA --out $X/nodir --base-date 2031-03-03; } > $X/S6.txt 2>&1
```

## 시나리오

| # | 다루는 AC ID | 절차 | 기대 결과 | 실패 경로·경계값 | 건너뛰기 조건 | 증거 앞머리 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | AC1~AC9 | bash: B0, B10, B1 | [없음 아님] `verify_exit=0`, `_ac1_`~`_ac9_` 아홉 번호, `bad=0`(`skipped` 포함. soffice 없어 skip이면 실패) | 빠진 번호의 AC는 테스트 부분 미확인. AC2 R1~R6 값·신호등 경계, AC3 단계 줄, AC4 공통 구간 날짜, AC5 범위, AC7 보존은 이 행이 원본 | 없음 | f15-S1 |
| 2 | AC1, AC8 | bash: B2 | [없음 아님] 판본 줄이 `LibreOffice 26.8.1.1 `로 시작(지원 판), `3.1.5`, 틀 두 줄의 `st=`(상태 낱말·신호등·가정 표시)가 A·B 서로 다름, `ab.env`의 `LA`·`RA`·`LB`·`RB`·`PA`·`PB` 여섯이 모두 비어 있지 않음(A: 단계 6·활동 행 40·되풀이 3·공통 구간 4, B: 단계 4·활동 행 20·되풀이 1·공통 구간 0, 시트 이름 넷이 A·B 서로 다름) | 하나라도 비면 #3~#6 미확인(픽스처가 명세 5절과 다름 → 결함). 판본이 다르면 재계산 행 미확인 | 없음 | f15-S2 |
| 3 | AC1, AC6, AC7, AC8 | bash: B3 | [양성] A·B 각각: `exit=0` 둘, 파일 이름 `wbs-v<계획 version>-r1.xlsx wbs-v<…>-r2.xlsx`, `rc_exit=0`, `sheets=`가 #2의 그 틀 네 이름과 같은 순서, `dump_same=1`, `--previous` 실행 `exit=0`, `prev_same=1` | `rc_exit`≠0이면 재계산 부분 미확인 | #2 실패 | f15-S3 |
| 4 | AC1, AC8 | bash: B3의 `scan` 줄 | [없음] A·B 각각 `err=0`, `miss=0 extra=0`(값 없는 수식 셀 주소 집합 = 명세 3.3 목록 ①②로 계산한 주소 집합), `g3=0`(③ 과제 없음), A는 `exp=11`(되풀이 3행 × 3 + 되풀이만 있는 단계 줄 1 × 2). 대조: #5·#10 | `miss`·`extra`가 0이 아니면 `at=`의 주소를 증거로 실패 | #3 실패 | f15-S3 |
| 5 | AC1 | bash: B4 첫 `scan` | [양성] `err`≥1(`_xlfn.`을 뺀 사본은 재계산 뒤 `#NAME?`. 같은 `scan`이 오류 값을 잡음, 0이면 #4 미확인) | | #3 실패 | f15-S4 |
| 6 | AC8 | bash: B5 줄5 | [없음] `tool=0`(엔진·테스트 코드에 A 틀의 이름·상태 낱말·신호등·가정 표시 글자 없음, 픽스처 폴더 뺌). 대조: #7 | `names`가 0이면 미확인 | #2 실패 | f15-S5 |
| 7 | AC8 | bash: B5 줄6 | [양성] `with_fixtures`≥1(같은 grep이 픽스처의 이름을 잡음) | | #2 실패 | f15-S5 |
| 8 | AC9 | bash: B6 앞 두 줄 | [없음] `exit=1`, `rows[qa-bad-1].group: ` 로 시작하는 줄 1, `files=0`(파일 안 만듦). 대조: #3(같은 입력 폴더 꼴에서 정상 입력이면 파일 2) | 오류 줄 접두가 다르면 실패 | #2 실패 | f15-S6 |
| 9 | AC9 | bash: B6 끝 | [없음 아님] `출력 폴더 없음`이 든 줄, `exit=2`(4절) | | #2 실패 | f15-S6 |
| 10 | AC1 | bash: B4 `swap`·둘째 `scan` | [양성] `miss=1 extra=1`(기대 빈 셀 하나에 숫자, 값 있는 수식 셀 하나에 `""`를 넣은 사본을 같은 `scan`이 두 주소로 잡음, `at=`에 `swap` 줄의 두 주소). 아니면 #4 미확인 | | #3 실패 | f15-S4 |

- `감리`·`TD`·`AD` grep(AC8 둘째 문장)은 [F-PL-14-qa.md](F-PL-14-qa.md) #13·#14와 같은 명령이다. 판정자는 그 두 행 결과를 이 AC에도 쓴다.

## AC 대응

| AC | 덮는 곳 |
| --- | --- |
| AC1 | #1 테스트(토요일 하루 활동·빈 값 기대 셀 목록), #2(soffice 지원 판), #3·#4(시트 이름·오류 0·빈 셀 주소 집합), #5·#10(대조) |
| AC2 | #1 테스트(신호등 경계는 수식 글자 복사 방식) |
| AC3 | #1 테스트 |
| AC4 | #1 테스트 |
| AC5 | #1 테스트 |
| AC6 | #1 테스트, #3(두 번 만든 덤프·`--previous` sha) |
| AC7 | #1 테스트, #3(`--previous` 실행이 이전 파일을 고치지 않음) |
| AC8 | #1 테스트(B 통과, B′ 과제 추가·순서 바꿈·보존), #2(A·B 글자 다름), #3·#4(B 구동), #6·#7(이름 grep), F-PL-14-qa #13·#14(과제 값 grep) |
| AC9 | #1 테스트, #8·#9 |

시나리오 10행, QA 판정 1회.
