#!/usr/bin/env node
// 시안 PNG와 내용 파일(deck.json)로 검토용 PPT를 만든다.
//
// 사용: node build-deck.js <시안 버전 폴더>
//   예: node <Plugin 루트>/tools/mockup/build-deck.js docs/design/ax-ui/mockups/v0
//
// 읽는 것: <버전>/src/deck.json, <버전>/png/*.png
// 쓰는 것: <버전>/<deck.json의 output>
// 화면은 그리지 않는다. 화면은 PNG이고, PPT에는 설명만 둔다.
// 슬라이드 종류와 필드는 tools/mockup/README.md 에 있다.
const fs = require("fs");
const path = require("path");
let pptxgen;
try { pptxgen = require("pptxgenjs"); } catch (e) {
  console.error("pptxgenjs가 없습니다. tools/mockup 폴더에서 npm install 을 먼저 실행하세요.");
  process.exit(1);
}

const VER = path.resolve(process.argv[2] || ".");
const D = JSON.parse(fs.readFileSync(path.join(VER, "src", "deck.json"), "utf8"));
const OUT = path.join(VER, D.output || "deck.pptx");
const PNG = path.join(VER, "png");
const hex = (c) => String(c).replace(/^#/, "").toUpperCase();
const C = Object.fromEntries(Object.entries(Object.assign({
  primary: "2F6FEB", ink: "141414", text: "4B4B4B", sub: "787878", muted: "999999",
  line: "DDDDDD", frame: "CBD2D4", panel: "F8F8F7", white: "FFFFFF", dark: "141414", darkText: "D0D0D0", darkSub: "9A9A9A",
}, D.theme && D.theme.colors)).map(([k, v]) => [k, hex(v)]));
// 어두운 슬라이드(표지·챕터)의 강조색과 바닥글색. 바탕(dark)을 브랜드 색으로 바꾸면 primary가 묻히므로 따로 받는다
C.darkAccent = C.darkAccent || C.primary;
C.darkFoot = C.darkFoot || "8A8A8A";
const F = (D.theme && D.theme.font) || "Arial";
const FOOT = D.footer || "";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.title = D.title || "화면 시안";
if (D.author) pres.author = D.author;
pres.theme = { headFontFace: F, bodyFontFace: F };
pres.defineSlideMaster({
  title: "DARK", background: { color: C.dark },
  objects: [{ text: { text: FOOT, options: { x: 0.6, y: 6.95, w: 6, h: 0.3, fontFace: F, fontSize: 9, color: C.darkFoot, margin: 0 } } }],
  slideNumber: { x: 12.2, y: 6.95, w: 0.6, h: 0.3, fontFace: F, fontSize: 9, color: C.darkFoot, align: "right" },
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: C.white },
  objects: [{ text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontFace: F, fontSize: 9, color: C.muted, margin: 0 } } }],
  slideNumber: { x: 12.2, y: 7.0, w: 0.6, h: 0.3, fontFace: F, fontSize: 9, color: C.muted, align: "right" },
});

// ---- 도우미 ----
function T(s, text, x, y, w, h, o = {}) {
  s.addText(text, Object.assign({ x, y, w, h, isTextBox: true, margin: 0, fontFace: F, fontSize: 12, color: C.text, valign: "middle" }, o));
}
function R(s, x, y, w, h, fill, o = {}) {
  const opt = { x, y, w, h, fill: fill ? { color: fill } : { type: "none" }, line: o.line ? { color: o.line, width: o.lw || 0.75 } : { type: "none" } };
  if (o.radius) opt.rectRadius = o.radius;
  if (o.shadow) opt.shadow = Object.assign({ type: "outer", color: "000000", opacity: 0.08, blur: 6, offset: 2, angle: 90 }, o.shadow === true ? {} : o.shadow);
  s.addShape(o.radius ? pres.shapes.ROUNDED_RECTANGLE : pres.shapes.RECTANGLE, opt);
}
function L(s, x1, y1, x2, y2, color, o = {}) {
  s.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    flipV: (y2 < y1) !== (x2 < x1) && x1 !== x2 && y1 !== y2,
    line: { color, width: o.w || 0.75, endArrowType: o.arrow ? "triangle" : undefined },
  });
}
const bullets = (items) => items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } }));
// 화면 장은 화면을 크게 두려고 머리를 줄인다
function screenHeader(s, d) {
  if (d.kicker) T(s, d.kicker, 0.4, 0.1, 9, 0.2, { fontSize: 8.5, bold: true, color: C.primary });
  T(s, d.title || "", 0.4, 0.3, 12.4, 0.36, { fontSize: 17, bold: true, color: C.ink });
  if (d.subtitle) T(s, d.subtitle, 0.4, 0.66, 12.4, 0.24, { fontSize: 10, color: C.sub });
}
function header(s, d) {
  if (d.kicker) T(s, d.kicker, 0.6, 0.38, 9, 0.3, { fontSize: 12, bold: true, color: C.primary });
  T(s, d.title || "", 0.6, 0.72, 12, 0.6, { fontSize: 28, bold: true, color: C.ink });
  if (d.subtitle) T(s, d.subtitle, 0.6, 1.34, 12.1, 0.36, { fontSize: 14, color: C.sub });
}
function pngSize(file) {
  const b = fs.readFileSync(file);
  return [b.readUInt32BE(16), b.readUInt32BE(20)];
}

// ---- 슬라이드 종류 ----
const KINDS = {
  cover(d) {
    const s = pres.addSlide({ masterName: "DARK" });
    T(s, d.title, 0.9, 1.7, 11.5, 0.8, { fontSize: 36, bold: true, color: C.white });
    if (d.subtitle) T(s, d.subtitle, 0.9, 2.6, 11.5, 0.6, { fontSize: 24, bold: true, color: C.white });
    if (d.line) { R(s, 0.9, 3.45, 0.5, 0.5, C.darkAccent); T(s, d.line, 1.6, 3.45, 10.8, 0.5, { fontSize: 16, color: C.darkText }); }
    if (d.note) T(s, d.note, 0.9, 5.9, 11.5, 0.4, { fontSize: 12, color: C.darkSub });
    return s;
  },
  contents(d) {
    const s = pres.addSlide({ masterName: "CONTENT" });
    header(s, d);
    const gap = Math.min(0.78, 4.6 / Math.max(1, d.rows.length));
    d.rows.forEach((r, i) => {
      const y = 2.05 + i * gap;
      L(s, 0.6, y, 12.7, y, C.line);
      T(s, r[0], 0.6, y + 0.12, 1.4, 0.5, { fontSize: 20, bold: true, color: C.primary });
      T(s, r[1], 2.2, y + 0.12, 8.5, 0.5, { fontSize: 20, bold: true, color: C.ink });
      if (r[2]) T(s, r[2], 10.9, y + 0.12, 1.8, 0.5, { fontSize: 14, color: C.sub, align: "right" });
    });
    return s;
  },
  divider(d) {
    const s = pres.addSlide({ masterName: "DARK" });
    T(s, d.num, 0.9, 1.3, 3, 1.1, { fontSize: 66, bold: true, color: C.darkAccent });
    T(s, d.title, 0.9, 2.75, 11.5, 0.8, { fontSize: 36, bold: true, color: C.white });
    if (d.desc) T(s, d.desc, 0.9, 3.75, 11.5, 0.5, { fontSize: 18, color: C.darkText });
    if (d.items) {
      T(s, d.itemsLabel || "주요 내용", 0.9, 4.8, 4, 0.3, { fontSize: 12, color: C.darkSub });
      T(s, d.items, 0.9, 5.15, 11.5, 0.5, { fontSize: 18, color: C.white });
    }
    return s;
  },
  // 왼쪽 화면 PNG(크게), 오른쪽 번호 설명. 캡션은 바닥글과 겹쳐 그리지 않고 발표자 노트에 붙인다
  screen(d) {
    const s = pres.addSlide({ masterName: "CONTENT" });
    screenHeader(s, d);
    const file = path.join(PNG, d.image + ".png");
    if (!fs.existsSync(file)) throw new Error("PNG 없음: " + file + " (shoot.py 를 먼저 실행)");
    const [pw, ph] = pngSize(file);
    const bw = 9.5, bh = 5.9;
    // 가로와 세로가 모두 들어가는 배율을 써야 화면을 자르지 않고 오른쪽 설명 공간을 확보할 수 있다.
    const k = Math.min(bw / pw, bh / ph), w = pw * k, h = ph * k;
    const x = 0.4, y = 0.98;
    // 흰 바탕에 흰 화면이라 테두리를 진하게, 그림자를 짙고 넓게 둔다
    R(s, x, y, w, h, C.white, { line: C.frame, shadow: { opacity: 0.22, blur: 14, offset: 4 } });
    s.addImage({ path: file, x, y, w, h, altText: d.alt || ("화면 시안 " + d.image) });
    const cx = x + w + 0.22, tx = cx + 0.34, tw = 12.95 - tx, top = 1.02;
    const n = (d.callouts || []).length, gap = (6.85 - top) / Math.max(n, 3);
    (d.callouts || []).forEach(([label, desc], i, a) => {
      const cy = top + i * gap;
      R(s, cx, cy, 0.3, 0.3, C.primary, { radius: 0.06 });
      T(s, String(i + 1), cx, cy, 0.3, 0.3, { fontSize: 11, bold: true, color: C.white, align: "center" });
      T(s, label, tx, cy - 0.02, tw, 0.3, { fontSize: 12, bold: true, color: C.ink });
      T(s, desc, tx, cy + 0.36, tw, gap - 0.5, { fontSize: 9.5, color: C.text, valign: "top", lineSpacingMultiple: 1.2 });
      if (i < a.length - 1) L(s, tx, cy + gap - 0.08, 12.9, cy + gap - 0.08, C.line);
    });
    if (d.caption) d.notes = [d.notes, d.caption].filter(Boolean).join("\n");
    return s;
  },
  // 화면 흐름: 열마다 상자, to 로 화살표
  flow(d) {
    const s = pres.addSlide({ masterName: "CONTENT" });
    header(s, d);
    const cols = d.columns, n = cols.length, gapX = 0.55;
    const bw = (12.15 - gapX * (n - 1)) / n, bh = 0.9, gapY = 0.18;
    const maxRows = Math.max(...cols.map((c) => c.length));
    const top = 2.0, areaH = maxRows * bh + (maxRows - 1) * gapY;
    const pos = {};
    cols.forEach((col, i) => {
      const colH = col.length * bh + (col.length - 1) * gapY;
      col.forEach((nd, j) => {
        const x = 0.6 + i * (bw + gapX), y = top + (areaH - colH) / 2 + j * (bh + gapY);
        pos[nd.id] = { x, y };
        R(s, x, y, bw, bh, nd.main ? C.primary : C.white, { radius: 0.08, line: nd.main ? C.primary : C.line, shadow: true });
        T(s, nd.id, x + 0.18, y + 0.1, bw - 0.36, 0.22, { fontSize: 10, bold: true, color: nd.main ? C.white : C.primary });
        T(s, nd.title, x + 0.18, y + 0.32, bw - 0.36, 0.32, { fontSize: 15, bold: true, color: nd.main ? C.white : C.ink });
        if (nd.desc) T(s, nd.desc, x + 0.18, y + 0.64, bw - 0.36, 0.24, { fontSize: 10.5, color: nd.main ? C.white : C.sub });
      });
    });
    cols.flat().forEach((nd) => (nd.to || []).forEach((t) => {
      const a = pos[nd.id], b = pos[t];
      if (b) L(s, a.x + bw, a.y + bh / 2, b.x, b.y + bh / 2, C.sub, { arrow: true, w: 1.25 });
    }));
    if (d.panel) {
      const ph = 0.55 + 0.32 * d.panel.bullets.length, py = top + areaH + 0.25;
      R(s, 0.6, py, 12.15, ph, C.panel, { radius: 0.08 });
      T(s, d.panel.title, 0.85, py + 0.12, 11.5, 0.3, { fontSize: 14, bold: true, color: C.ink });
      T(s, bullets(d.panel.bullets), 0.85, py + 0.45, 11.6, ph - 0.55, { fontSize: 12, valign: "top", paraSpaceAfter: 3 });
    }
    return s;
  },
  // 톤앤매너 요약: 색 견본, 상태 칩, 규칙, 오른쪽 글꼴 패널
  swatches(d) {
    const s = pres.addSlide({ masterName: "CONTENT" });
    header(s, d);
    T(s, d.colorsTitle || "색", 0.6, 2.0, 6, 0.3, { fontSize: 14, bold: true, color: C.ink });
    (d.colors || []).forEach(([c, name, val], i) => {
      const x = 0.6 + i * 0.86;
      R(s, x, 2.4, 0.72, 0.72, hex(c), { radius: 0.06, line: C.line });
      T(s, name, x, 3.18, 0.84, 0.25, { fontSize: 10, bold: true, color: C.ink });
      T(s, val || "", x, 3.42, 0.86, 0.25, { fontSize: 8, color: C.sub });
    });
    if (d.chips) {
      T(s, d.chipsTitle || "상태", 0.6, 3.95, 6.5, 0.3, { fontSize: 14, bold: true, color: C.ink });
      d.chips.forEach(([label, bg, fg], i) => {
        R(s, 0.6 + i * 1.5, 4.4, 1.3, 0.34, hex(bg), { radius: 0.17 });
        T(s, label, 0.6 + i * 1.5, 4.4, 1.3, 0.34, { fontSize: 11, bold: true, color: hex(fg), align: "center" });
      });
    }
    if (d.bullets) T(s, bullets(d.bullets), 0.6, 4.95, 6.4, 1.6, { fontSize: 12, valign: "top", paraSpaceAfter: 4 });
    if (d.panel) {
      R(s, 7.4, 2.0, 5.35, 4.45, C.panel, { radius: 0.08 });
      let y = 2.18;
      d.panel.forEach(([text, size, bold]) => {
        const h = size * 0.022 + 0.12;
        T(s, text, 7.65, y, 4.9, h, { fontSize: size, bold: !!bold, color: bold ? C.ink : C.text });
        y += h + 0.12;
      });
    }
    return s;
  },
  table(d) {
    const s = pres.addSlide({ masterName: "CONTENT" });
    header(s, d);
    const y0 = 2.0, rh = Math.min(0.52, 4.1 / Math.max(1, d.rows.length));
    let x = 0.6;
    const xs = d.columns.map(([, w]) => { const v = x; x += w; return v; });
    R(s, 0.6, y0, 12.15, 0.42, C.panel);
    L(s, 0.6, y0, 12.75, y0, C.ink, { w: 2 });
    d.columns.forEach(([name, w], i) => T(s, name, xs[i] + 0.15, y0, w - 0.25, 0.42, { fontSize: 12, bold: true, color: C.ink }));
    d.rows.forEach((r, j) => {
      const y = y0 + 0.42 + j * rh;
      L(s, 0.6, y + rh, 12.75, y + rh, C.line);
      r.forEach((cell, i) => T(s, cell, xs[i] + 0.15, y, d.columns[i][1] - 0.25, rh,
        { fontSize: i === 0 ? 12 : i === r.length - 1 ? 11 : 12, bold: i === 0, color: i === 0 ? C.ink : i === r.length - 1 ? C.sub : C.text }));
    });
    if (d.footnote) T(s, d.footnote, 0.6, 6.3, 12.1, 0.45, { fontSize: 10, color: C.sub, valign: "top" });
    return s;
  },
};

for (const d of D.slides) {
  const make = KINDS[d.type];
  if (!make) throw new Error("모르는 슬라이드 종류: " + d.type);
  const s = make(d);
  if (d.notes) s.addNotes(d.notes);
}

// 폴더 항목이 든 ZIP은 클라우드 저장소에서 열리지 않는 경우가 있어 지우고 쓴다.
(async () => {
  const JSZip = require("jszip"); // pptxgenjs 의존성
  const src = await JSZip.loadAsync(await pres.write({ outputType: "nodebuffer" }));
  const out = new JSZip(); // remove()는 폴더 안 파일까지 지우므로 파일 항목만 옮긴다
  for (const [name, f] of Object.entries(src.files)) {
    if (!f.dir) out.file(name, await f.async("nodebuffer"), { createFolders: false });
  }
  fs.writeFileSync(OUT, await out.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log("written", OUT);
  // 저장소 크기 제한은 커밋 때서야 드러나므로 PPT를 쓴 직후 과제 설정과 견주어 본다. 결과 코드를 그대로 돌려준다
  // Windows의 python3 실행 별칭은 실제 인터프리터가 아닐 수 있다.
  // 실행기만 탐색하고, 일단 시작한 검사의 실패는 다른 실행기로 재시도하지 않는다.
  const { spawnSync } = require("child_process");
  const candidates = process.platform === "win32" ? [["python"], ["py", "-3"], ["python3"]] : [["python3"], ["python"]];
  for (const [command, ...args] of candidates) {
    if (spawnSync(command, [...args, "-c", "import tomllib"], { stdio: "ignore" }).status !== 0) continue;
    const result = spawnSync(command, [...args, path.join(__dirname, "size_check.py"), OUT], { stdio: "inherit" });
    if (result.status !== null) process.exit(result.status);
    break;
  }
  console.error("PPT 크기 검사를 실행하지 못했습니다. Python 3.11 이상이 필요합니다.");
  process.exit(2);
})();
