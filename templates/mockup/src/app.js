// 화면 시안 뼈대. index.html?s=<화면 ID> 로 화면 하나를 그린다.
// 표시 값은 예시만 쓴다. 고객 원본 값은 넣지 않는다.
const S = new URLSearchParams(location.search).get("s") || "f-xx-01";

// ---- 과제 값으로 바꾼다 ----
const BRAND = "<회사>";
const SERVICE = "<서비스 이름>";
const STAMP = "데이터 기준 2026.01.01 06:00"; // 예시 값. 꺾쇠(<영문...>)는 HTML 태그로 읽혀 사라지므로 쓰지 않는다
const TABS = [["f-xx-01", "<메뉴 1>"], ["f-xx-02", "<메뉴 2>"]];
const TAB_OF = { "f-xx-01": "f-xx-01", "f-xx-02": "f-xx-02", "st-error": "f-xx-01" };

// ---- 공통 부품 ----
// 상태는 색만으로 구분하지 않는다: 색 + 기호 + 글자
const LV = { ok: ["✓", "정상"], watch: ["!", "주의"], alarm: ["!!", "경고"], na: ["–", "미수집"] };
const chip = (lv, t) => `<span class="chip ${lv}"><i>${LV[lv] ? LV[lv][0] : ""}</i>${t || (LV[lv] ? LV[lv][1] : "")}</span>`;
const legend = () => `<div class="legend">${chip("ok")}${chip("watch")}${chip("alarm")}${chip("na")}</div>`;
// 모든 화면 상단에 데이터 기준 시각을 둔다
function topbar(opt = {}) {
  const st = opt.stamp || `<span class="stamp"><span class="dot"></span>${STAMP}</span>`;
  return `<header class="top">
    <div class="brand"><span class="sym"></span>${BRAND}<span class="div"></span><span class="svc">${SERVICE}</span></div>
    <nav class="nav">${TABS.map(([id, t]) => `<a class="${TAB_OF[S] === id ? "on" : ""}">${t}</a>`).join("")}</nav>
    <div class="right">${st}<span class="user">나</span></div></header>`;
}
const head = (title, desc, right = "") => `<div class="head"><div><h1>${title}</h1><div class="desc">${desc}</div></div>
  <div class="filters">${right}</div></div>`;

// ---- 화면 ----  (함수 이름에 top, name 같은 브라우저 전역 이름을 쓰지 않는다)
const SCREENS = {};
SCREENS["f-xx-01"] = () => topbar() + `<main class="page">
  ${head("<화면 이름>", "<이 화면에서 무엇을 판단하는지 한 줄>", `<span class="select"><small>기간</small>최근 14일<span class="car">▼</span></span>`)}
  <section class="card" style="flex:1;margin-bottom:24px">
    <div class="ch"><h2>&lt;카드 제목&gt;<small>예시 값</small></h2>${legend()}</div>
    <table class="t"><thead><tr><th>상태</th><th>대상</th><th class="l">근거</th></tr></thead><tbody>
      <tr><td>${chip("alarm")}</td><td class="strong">대상 A</td><td class="l">근거 한 줄</td></tr>
      <tr><td>${chip("ok")}</td><td class="strong">대상 B</td><td class="l">—</td></tr>
    </tbody></table>
  </section></main>`;
SCREENS["f-xx-02"] = () => topbar() + `<main class="page">${head("<화면 2>", "<한 줄>")}<section class="card" style="flex:1;margin-bottom:24px"></section></main>`;
SCREENS["st-error"] = () => topbar({ stamp: `<span class="stamp none"><span class="dot"></span>데이터 기준 —</span>` }) + `<main class="page">
  ${head("<화면 이름>", "결과를 받지 못하면 이전 값을 지우고 다시 시도를 안내합니다.")}
  <section class="card" style="flex:1;margin-bottom:24px;display:flex">
    <div class="empty"><div class="big">!</div><h3>결과를 불러오지 못했습니다</h3><p>연결 상태를 확인한 뒤 다시 시도하세요.</p>
      <div style="display:flex;gap:8px;margin-top:8px"><span class="btn">다시 시도</span></div></div></section></main>`;

document.body.innerHTML = (SCREENS[S] || SCREENS["f-xx-01"])();
document.title = "시안 · " + S;
