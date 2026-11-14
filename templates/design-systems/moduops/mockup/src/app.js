// ModuOps 디자인 시스템 시안 뼈대. index.html?s=<화면 ID> 로 화면 하나를 그린다.
// 표시 값은 예시만 쓴다. 고객 원본 값은 넣지 않는다. 꺾쇠(<영문...>)는 HTML 태그로 읽혀 사라지므로 쓰지 않는다.
const S = new URLSearchParams(location.search).get("s") || "f-xx-01";

// ---- 과제 값으로 바꾼다 ----
const SERVICE = "서비스 이름";
const PROJECT = "과제 이름";
const STAMP = "데이터 기준 2026-01-01 06:00"; // 모든 화면 상단에 데이터 기준 시각
// [화면 ID, 메뉴, 아이콘, 꼬리표(선택: 들어갈 마일스톤 등)]
const MENU = [["f-xx-01", "메뉴 1", "☰", ""], ["f-xx-02", "메뉴 2", "▦", ""]];
const MENU_OF = { "st-empty": "f-xx-01", "st-error": "f-xx-01" };

// ---- 공통 부품 ----
// 상태는 색 + 기호 + 글자. ok=통과·완료(success), run=진행 중(info), wait=사람 대기·주의(caution), fail=실패·멈춤(warning), na=미확인(inactive)
const LV = { ok: "✓", run: "●", wait: "!", fail: "✕", na: "–", plain: "" };
const chip = (lv, t) => `<span class="chip ${lv}">${LV[lv] ? `<i>${LV[lv]}</i>` : ""}${t}</span>`;
const legend = () => `<div class="legend">${chip("ok", "정상")}${chip("run", "진행 중")}${chip("wait", "주의")}${chip("fail", "실패")}${chip("na", "미확인")}</div>`;

function shell(body, opt = {}) {
  const cur = MENU_OF[S] || S;
  const stamp = opt.fail
    ? `<span class="stamp fail"><span class="dot"></span>불러오기 실패 · 2026-01-01 06:00</span>`
    : `<span class="stamp"><span class="dot"></span>${STAMP}</span>`;
  return `<div class="app">
  <aside class="side">
    <div class="logo"><span class="sym"></span>${SERVICE}</div>
    <div class="proj"><small>과제</small><b>${PROJECT}</b></div>
    <div class="grp">메뉴</div>
    ${MENU.map(([id, t, ic, ms]) => `<a class="${id === cur ? "on" : ""}"><span class="ic">${ic}</span>${t}${ms ? `<span class="ms">${ms}</span>` : ""}</a>`).join("")}
    <div class="foot">표시 값은 예시입니다</div>
  </aside>
  <div class="main">
    <header class="top"><span class="crumb">${PROJECT} / <b>${(MENU.find((m) => m[0] === cur) || MENU[0])[1]}</b></span>
      <div class="right">${stamp}<span class="user">나</span></div></header>
    <main class="page">${body}</main>
  </div></div>`;
}
const head = (title, desc, right = "") => `<div class="head"><div><h1>${title}</h1><div class="desc">${desc}</div></div><div class="tools">${right}</div></div>`;

// ---- 화면 ----  (함수 이름에 top, name 같은 브라우저 전역 이름을 쓰지 않는다)
const SCREENS = {};
SCREENS["f-xx-01"] = () => shell(`
  ${head("화면 이름", "이 화면에서 무엇을 판단하는지 한 줄", `<span class="select"><small>기간</small>최근 14일<span class="car">▼</span></span><span class="btn line">↻ 다시 읽기</span>`)}
  <div class="kpis">
    <div class="kpi"><small>지표 1</small><div class="v">12<span>건</span></div><div class="sub">${chip("ok", "정상 10")}</div></div>
    <div class="kpi"><small>지표 2</small><div class="v">3<span>건</span></div><div class="sub">${chip("wait", "주의 3")}</div></div>
    <div class="kpi"><small>지표 3</small><div class="v">1<span>건</span></div><div class="sub">${chip("fail", "실패 1")}</div></div>
    <div class="kpi"><small>지표 4</small><div class="v">–<span></span></div><div class="sub">${chip("na", "미수집")}</div></div>
  </div>
  <section class="card" style="flex:1;min-height:0">
    <div class="ch"><h2>카드 제목<small>예시 값</small></h2>${legend()}</div>
    <table class="t"><thead><tr><th>대상</th><th style="width:140px">상태</th><th>근거</th><th class="r" style="width:120px">값 <span class="unit">(단위)</span></th></tr></thead><tbody>
      <tr><td class="t1">대상 A</td><td>${chip("fail", "실패")}</td><td>근거 한 줄</td><td class="r">42</td></tr>
      <tr><td class="t1">대상 B</td><td>${chip("ok", "정상")}</td><td>—</td><td class="r">17</td></tr>
      <tr><td class="t1">대상 C</td><td>${chip("na", "미확인")}</td><td>값을 받지 못함 (0이 아님)</td><td class="r hatch"></td></tr>
    </tbody></table>
  </section>`);
SCREENS["f-xx-02"] = () => shell(`${head("화면 2", "한 줄")}<section class="card" style="flex:1"></section>`);
SCREENS["st-empty"] = () => shell(`${head("화면 이름", "보여 줄 값이 없을 때")}
  <section class="card" style="flex:1;display:flex"><div class="empty"><div class="big na">–</div><h3>아직 값이 없습니다</h3><p>왜 비어 있는지와 언제 생기는지를 한두 문장으로.</p></div></section>`);
SCREENS["st-error"] = () => shell(`${head("화면 이름", "결과를 받지 못하면 이전 값을 지우고 다시 시도를 안내합니다.")}
  <section class="card" style="flex:1;display:flex"><div class="empty"><div class="big fail">✕</div><h3>결과를 불러오지 못했습니다</h3><p>연결 상태를 확인한 뒤 다시 시도하세요.</p><span class="btn line">↻ 다시 읽기</span></div></section>`, { fail: true });

document.body.innerHTML = (SCREENS[S] || SCREENS["f-xx-01"])();
document.title = "시안 · " + S;
