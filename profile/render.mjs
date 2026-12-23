import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync, unlinkSync } from "node:fs";
import { createHash } from "node:crypto";
import { fileURLToPath } from "node:url";
import path from "node:path";
import sharp from "sharp";
import subsetFont from "subset-font";
import * as simpleIcons from "simple-icons";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const cfg = JSON.parse(readFileSync(path.join(ROOT, "profile/config.json"), "utf8"));
const CARDS = path.join(ROOT, "profile/cards");
mkdirSync(CARDS, { recursive: true });

/* ---------- helpers ---------- */
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const unesc = (s) => s.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"').replace(/&amp;/g, "&");
const hash = (s) => { let h = 2166136261; for (const c of String(s)) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
const prng = (seed) => { let a = seed >>> 0; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; };
const D = (s) => `d${Math.round(Math.max(0, s) * 20)}`;
const trunc = (s, n) => (s.length > n ? s.slice(0, n - 1) + "…" : s);
const wrap = (s, n) => { const out = []; let line = ""; for (const w of s.split(/\s+/)) { if ((line + " " + w).trim().length > n) { if (line) out.push(line); line = w; } else line = (line + " " + w).trim(); } if (line) out.push(line); return out; };
const iso = (d) => d.toISOString().slice(0, 10);
const CW = 0.6; // JetBrains Mono advance in em

/* ---------- theme ---------- */
const hex2 = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
const mix = (a, b, f) => "#" + hex2(a).map((v, i) => Math.round(v + (hex2(b)[i] - v) * f).toString(16).padStart(2, "0")).join("");
function shades7(levels) { const st = levels.slice(1); return Array.from({ length: 7 }, (_, i) => { const p = (i / 6) * (st.length - 1); const k = Math.min(st.length - 2, Math.floor(p)); return mix(st[k], st[k + 1], p - k); }); }
const themes = ["light", "dark"].map((name) => ({ name, ...cfg.palette[name], f: shades7(cfg.palette[name].levels) }));

/* ---------- data (from your GitHub account only) ---------- */
const dataPath = path.join(ROOT, "profile/data/github.json");
if (!existsSync(dataPath)) { console.error("No GitHub data. Run `npm run fetch` with GITHUB_TOKEN set first."); process.exit(1); }
const data = JSON.parse(readFileSync(dataPath, "utf8"));
if (!data.days?.length) { console.error("GitHub data has no contribution days."); process.exit(1); }

/* ---------- fonts ---------- */
const fontDir = path.join(ROOT, "node_modules/@fontsource/jetbrains-mono/files");
const fontSrc = { 400: readFileSync(path.join(fontDir, "jetbrains-mono-latin-400-normal.woff2")), 700: readFileSync(path.join(fontDir, "jetbrains-mono-latin-700-normal.woff2")) };
const fontCache = new Map();
async function fontFace(chars, weight) {
  const key = weight + chars; if (fontCache.has(key)) return fontCache.get(key);
  const buf = await subsetFont(fontSrc[weight], chars, { targetFormat: "woff2" });
  const css = `@font-face{font-family:JBM;font-weight:${weight};src:url(data:font/woff2;base64,${buf.toString("base64")}) format("woff2")}`;
  fontCache.set(key, css); return css;
}

/* ---------- icons ---------- */
const iconIndex = new Map();
for (const ic of Object.values(simpleIcons)) { if (!ic?.slug) continue; iconIndex.set(ic.slug, ic); iconIndex.set(ic.title.toLowerCase().replace(/[^a-z0-9]/g, ""), ic); }
const norm = (n) => n.toLowerCase().replace(/\+/g, "plus").replace(/#/g, "sharp").replace(/\./g, "dot").replace(/[^a-z0-9]/g, "");
const LINE = (t, inner) => `<g fill="none" stroke="${t.text}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${inner}</g>`;
const lineIcons = {
  csharp: `<path d="M10 7.5a5.5 5.5 0 1 0 0 9"/><path d="M15 8v8M18.5 8v8M13.5 10.5h6.5M13.5 13.5h6.5"/>`,
  linkedin: `<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10.5V17M8 7.2v.1M12 17v-6.5M12 13.2a3 3 0 0 1 6 0V17"/>`,
  sqlserver: `<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6"/>`,
  networking: `<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="18" r="2.5"/><path d="M10.8 7.2L6.2 15.8M13.2 7.2l4.6 8.6M7.5 18h9"/>`,
  default: `<path d="M8 6l-6 6 6 6M16 6l6 6-6 6M14 4l-4 16"/>`,
};
function iconSvg(name, t) { // returns markup in a 24x24 box
  const ic = iconIndex.get(({ css3: "css" })[norm(name)] ?? norm(name));
  if (ic) return `<path d="${ic.path}" fill="${t.text}"/>`;
  return LINE(t, lineIcons[norm(name)] ?? lineIcons.default);
}

/* ---------- animation css ---------- */
function css(t, P, body) {
  const a = (0.4 / P) * 100, c = 94, e = c + 1.5, f = (n) => +n.toFixed(2);
  const used = [...new Set([...body.matchAll(/\bd(\d+)\b/g)].map((m) => +m[1]))].sort((x, y) => x - y);
  const cls = [`.l${0}{fill:${t.levels[0]}}`, ...t.levels.slice(1).map((v, i) => `.l${i + 1}{fill:${v}}`), ...t.f.map((v, i) => `.f${i + 1}{fill:${v}}`)].join("");
  return `text{font-family:JBM,ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}${cls}.hl{fill:${t.levels[4]};stroke:${t.text};stroke-width:2}.sw{opacity:0;fill:${t.name === "dark" ? "#FFD9DA" : "#FFB3AE"}}
.p,.fd,.dr,.fl,.gr,.sw,.sp{transform-box:fill-box;transform-origin:center}.gr{transform-origin:50% 0}
.p{animation:pop ${P}s linear infinite backwards}.fd{animation:fade ${P}s linear infinite backwards}.dr{animation:drop ${P}s linear infinite backwards}.fl{animation:flip ${P}s linear infinite backwards}.gr{animation:grow ${P}s linear infinite backwards}.sw{animation:sweep ${P}s linear infinite backwards}
${used.map((n) => `.d${n}{animation-delay:${n / 20}s}`).join("")}
@keyframes pop{0%{opacity:0;transform:scale(.3)}${f(a)}%{opacity:1;transform:scale(1.15)}${f(a * 1.8)}%{opacity:1;transform:scale(1)}${c}%{opacity:1;transform:scale(1)}${e}%{opacity:0;transform:scale(.3)}100%{opacity:0;transform:scale(.3)}}
@keyframes fade{0%{opacity:0}${f(a)}%{opacity:1}${c}%{opacity:1}${e}%{opacity:0}100%{opacity:0}}
@keyframes drop{0%{opacity:0;transform:translateY(-80px)}${f(a)}%{opacity:1;transform:translateY(3px)}${f(a * 1.8)}%{transform:translateY(0)}${c}%{opacity:1;transform:translateY(0)}${e}%{opacity:0;transform:translateY(0)}100%{opacity:0}}
@keyframes flip{0%{opacity:0;transform:scaleX(0)}${f(a * 2)}%{opacity:1;transform:scaleX(1)}${c}%{opacity:1;transform:scaleX(1)}${e}%{opacity:0;transform:scaleX(0)}100%{opacity:0;transform:scaleX(0)}}
@keyframes grow{0%{transform:scaleY(0)}${f(a * 2)}%{transform:scaleY(1)}${c}%{transform:scaleY(1)}${e}%{transform:scaleY(0)}100%{transform:scaleY(0)}}
@keyframes sweep{0%{opacity:0}${f(a)}%{opacity:.85}${f(a * 2)}%{opacity:0}100%{opacity:0}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}`;
}

async function wrapSvg({ w, h, body, label, P = 13 }, t) {
  const chars = [...new Set([...body.matchAll(/>([^<>]+)</g)].map((m) => unesc(m[1])).join("") + "…0123456789")].join("");
  const bold = body.includes('font-weight="700"');
  const faces = (await fontFace(chars, 400)) + (bold ? await fontFace(chars, 700) : "");
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${esc(label)}"><title>${esc(label)}</title><style>${faces}${css(t, P, body)}</style><rect width="${w}" height="${h}" rx="14" fill="${t.card}"/><rect x=".75" y=".75" width="${w - 1.5}" height="${h - 1.5}" rx="13.5" fill="none" stroke="${t.border}" stroke-width="1.5"/>${body}</svg>\n`;
}

/* shared bits */
const txt = (x, y, s, { size = 20, fill, weight, anchor, cls = "", extra = "" } = {}) =>
  `<text x="${x}" y="${y}" font-size="${size}"${fill ? ` fill="${fill}"` : ""}${weight ? ` font-weight="${weight}"` : ""}${anchor ? ` text-anchor="${anchor}"` : ""}${cls ? ` class="${cls}"` : ""}${extra}>${esc(s)}</text>`;
const title = (t, s, x = 40, y = 48) => `<rect x="${x}" y="${y - 16}" width="16" height="16" rx="3" class="l4"/>${txt(x + 28, y, s, { size: 24, fill: t.text, weight: 700 })}`;

/* ---------- 5x7 pixel font ---------- */
const FONT = {
  A: "01110 10001 10001 11111 10001 10001 10001", B: "11110 10001 10001 11110 10001 10001 11110", C: "01110 10001 10000 10000 10000 10001 01110",
  D: "11110 10001 10001 10001 10001 10001 11110", E: "11111 10000 10000 11110 10000 10000 11111", F: "11111 10000 10000 11110 10000 10000 10000",
  G: "01110 10001 10000 10111 10001 10001 01111", H: "10001 10001 10001 11111 10001 10001 10001", I: "01110 00100 00100 00100 00100 00100 01110",
  J: "00111 00010 00010 00010 00010 10010 01100", K: "10001 10010 10100 11000 10100 10010 10001", L: "10000 10000 10000 10000 10000 10000 11111",
  M: "10001 11011 10101 10101 10001 10001 10001", N: "10001 11001 10101 10011 10001 10001 10001", O: "01110 10001 10001 10001 10001 10001 01110",
  P: "11110 10001 10001 11110 10000 10000 10000", Q: "01110 10001 10001 10001 10101 10010 01101", R: "11110 10001 10001 11110 10100 10010 10001",
  S: "01111 10000 10000 01110 00001 00001 11110", T: "11111 00100 00100 00100 00100 00100 00100", U: "10001 10001 10001 10001 10001 10001 01110",
  V: "10001 10001 10001 10001 10001 01010 00100", W: "10001 10001 10001 10101 10101 11011 10001", X: "10001 10001 01010 00100 01010 10001 10001",
  Y: "10001 10001 01010 00100 00100 00100 00100", Z: "11111 00001 00010 00100 01000 10000 11111",
  0: "01110 10001 10011 10101 11001 10001 01110", 1: "00100 01100 00100 00100 00100 00100 01110", 2: "01110 10001 00001 00010 00100 01000 11111",
  3: "11110 00001 00001 01110 00001 00001 11110", 4: "00010 00110 01010 10010 11111 00010 00010", 5: "11111 10000 11110 00001 00001 10001 01110",
  6: "00110 01000 10000 11110 10001 10001 01110", 7: "11111 00001 00010 00100 01000 01000 01000", 8: "01110 10001 10001 01110 10001 10001 01110",
  9: "01110 10001 10001 01111 00001 00010 01100", "-": "00000 00000 00000 11111 00000 00000 00000", ".": "00000 00000 00000 00000 00000 01100 01100",
  _: "00000 00000 00000 00000 00000 00000 11111", " ": "00000 00000 00000 00000 00000 00000 00000",
};

/* ---------- face ---------- */
async function faceGrid() {
  if (!cfg.photo) return null;
  const p = path.join(ROOT, cfg.photo);
  if (!existsSync(p)) return null;
  const { data: px } = await sharp(p).resize(40, 40, { fit: "cover" }).greyscale().blur(0.7).normalise().raw().toBuffer({ resolveWithObject: true });
  const inside = Array.from(px, (v, i) => { const x = i % 40, y = Math.floor(i / 40); return ((x - 19.5) / 16) ** 2 + ((y - 20.5) / 19.5) ** 2 <= 1; });
  const sorted = px.filter((_, i) => inside[i]).sort((a, b) => a - b); // rank-based levels: use all 7 shades evenly
  const rank = (v) => sorted.findIndex((s) => s >= v) / sorted.length;
  return Array.from(px, (v, i) => (inside[i] ? rank(v) : -1));
}

/* ================= CARDS ================= */
async function cardHeader(t) {
  const W = 1280, H = 420; let b = "";
  const face = await faceGrid();
  if (face) {
    for (let i = 0; i < 1600; i++) {
      const x = i % 40, y = Math.floor(i / 40), v = face[i];
      let cls = "l0";
      if (v >= 0) { const s = t.name === "light" ? 1 - v : v; cls = "f" + (1 + Math.min(6, Math.floor(s * 7))); }
      b += `<rect class="p ${D(((x + y) / 78) * 2.6)} ${cls}" x="${30 + x * 9}" y="${30 + y * 9}" width="8" height="8" rx="2"/>`;
    }
  }
  const hasFace = !!face, GX = hasFace ? 440 : 40, GY = 40, S = 12, COLS = hasFace ? 67 : 100, ROWS = 15;
  const name = cfg.shortName.toUpperCase().slice(0, 8);
  const ncols = name.length * 6 - 1, off = Math.floor((COLS - ncols) / 2);
  const lit = new Map();
  [...name].forEach((ch, li) => (FONT[ch] ?? FONT[" "]).split(" ").forEach((row, cy) => [...row].forEach((v, cx) => { if (v === "1") lit.set(`${off + li * 6 + cx},${4 + cy}`, off + li * 6 + cx - off); })));
  const r = prng(2024);
  for (let c = 0; c < COLS; c++) for (let rw = 0; rw < ROWS; rw++) {
    const q = r(), lv = q < 0.55 ? 0 : q < 0.82 ? 1 : 2;
    b += `<rect class="p ${D(c * 0.03)} l${lv}" x="${GX + c * S}" y="${GY + rw * S}" width="10" height="10" rx="2"/>`;
  }
  for (const [k, k2] of lit) { const [c, rw] = k.split(",").map(Number); const x = GX + c * S, y = GY + rw * S;
    b += `<rect class="fd ${D(1.4 + k2 * 0.03)} l4" x="${x}" y="${y}" width="10" height="10" rx="2"/>`;
    b += `<rect class="sw ${D(3 + k2 * 0.03)}" x="${x}" y="${y}" width="10" height="10" rx="2"/>`; }
  let y = 292;
  for (const line of wrap(cfg.role, 60)) { b += txt(GX, y, line, { size: 24, fill: t.text, cls: `fd ${D(2.2)}` }); y += 34; }
  b += txt(GX, y + 6, cfg.location, { size: 20, fill: t.muted, cls: `fd ${D(2.5)}` });
  b += txt(GX, y + 40, "@" + cfg.username, { size: 20, fill: t.levels[3], cls: `fd ${D(2.8)}` });
  return { w: W, h: H, body: b, label: `${cfg.shortName}: ${cfg.role}. ${cfg.location}`, P: 13 };
}

function cardAbout(t) {
  const W = 1280, n = cfg.about.length, RH = 78, H = 110 + (n - 1) * RH + 70; let b = title(t, "git log --graph");
  const today = new Date();
  const dateOf = (c) => { if (c.date) return c.date; const w = (c.when ?? "").toLowerCase(); const d = new Date(today); if (w === "today") return iso(d); if (w === "this week") { d.setDate(d.getDate() - 3); return iso(d); } if (w === "last month") { d.setDate(d.getDate() - 30); return iso(d); } return c.when ?? ""; };
  cfg.about.forEach((c, i) => {
    const cy = 120 + i * RH, dl = 0.3 + i * 0.55, h7 = createHash("sha1").update(c.message).digest("hex").slice(0, 7);
    if (i < n - 1) b += `<rect class="gr ${D(dl + 0.15)} l2" x="68.5" y="${cy + 14}" width="3" height="${RH - 28}"/>`;
    b += `<rect class="p ${D(dl)} ${i === 0 ? "l4" : "l3"}" x="60" y="${cy - 10}" width="20" height="20" rx="4"/>`;
    const head = i === 0 ? " (HEAD -> main)" : "";
    const room = Math.floor((1280 - 120 - 40 - 150) / (20 * CW)) - 8 - head.length;
    b += `<text x="110" y="${cy + 7}" font-size="22" class="fd ${D(dl + 0.1)}"><tspan fill="${t.levels[3]}">${h7}</tspan>${head ? `<tspan dx="13" fill="${t.levels[4]}" font-weight="700">${esc(head.trim())}</tspan>` : ""}<tspan dx="13" fill="${t.text}">${esc(trunc(c.message, room))}</tspan></text>`;
    b += txt(1240, cy + 7, dateOf(c), { size: 20, fill: t.muted, anchor: "end", cls: `fd ${D(dl + 0.1)}` });
  });
  return { w: W, h: H, body: b, label: "About me as a git log: " + cfg.about.map((c) => c.message).join("; "), P: 13 };
}

function cardStack(t) {
  const W = 1280, per = 8, gap = 16, tw = (W - 80 - gap * (per - 1)) / per, rows = Math.max(1, Math.ceil(cfg.stack.length / per)), H = 84 + rows * (tw + gap) + 8;
  let b = title(t, "stack");
  for (let i = 0; i < rows * per; i++) {
    const x = 40 + (i % per) * (tw + gap), y = 80 + Math.floor(i / per) * (tw + gap), name = cfg.stack[i];
    if (!name) { b += `<rect x="${x}" y="${y}" width="${tw}" height="${tw}" rx="10" class="l0" opacity=".5"/>`; continue; }
    b += `<rect x="${x}" y="${y}" width="${tw}" height="${tw}" rx="10" class="l0"/>`;
    b += `<g class="fl ${D(i * 0.2)}"><rect x="${x}" y="${y}" width="${tw}" height="${tw}" rx="10" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/><rect x="${x + 12}" y="${y + 12}" width="10" height="10" rx="2" class="l${1 + (i % 4)}"/><g transform="translate(${x + tw / 2 - 28} ${y + 26}) scale(2.333)">${iconSvg(name, t)}</g>${txt(x + tw / 2, y + tw - 22, trunc(name, 10), { size: 20, fill: t.text, anchor: "middle" })}</g>`;
  }
  return { w: W, h: H, body: b, label: "Tech stack: " + cfg.stack.join(", "), P: 13 };
}

function cardStats(t) {
  const W = 630, H = 450, items = [["commits", data.commits], ["PRs", data.pullRequests], ["issues", data.issues], ["stars", data.stars], ["repos", data.repos]];
  const max = Math.max(...items.map((i) => i[1]), 1), bh = 24, gp = 4, bw = 64, base = 388;
  let b = title(t, "stats");
  b += `<rect x="40" y="${base + 2}" width="${W - 80}" height="2" rx="1" fill="${t.border}"/>`;
  items.forEach(([label, v], i) => {
    const n = v <= 0 ? 0 : Math.max(1, Math.round((Math.log1p(v) / Math.log1p(max)) * 10)), x = 59 + i * 112, cd = i * 0.25;
    for (let k = 0; k < n; k++) b += `<rect class="dr ${D(cd + k * 0.09)} l${Math.min(4, 1 + Math.floor((k * 4) / n))}" x="${x}" y="${base - (k + 1) * (bh + gp)}" width="${bw}" height="${bh}" rx="4"/>`;
    b += txt(x + bw / 2, base - n * (bh + gp) - 12, Number(v).toLocaleString("en-US"), { size: 24, fill: t.text, weight: 700, anchor: "middle", cls: `fd ${D(cd + n * 0.09 + 0.2)}` });
    b += txt(x + bw / 2, base + 34, label, { size: 18, fill: t.muted, anchor: "middle" });
  });
  return { w: W, h: H, body: b, label: "GitHub stats: " + items.map(([l, v]) => `${v} ${l}`).join(", "), P: 12 };
}

function cardLangs(t) {
  const W = 630, H = 450; let entries = Object.entries(data.languages).sort((a, b) => b[1] - a[1]);
  const tot = entries.reduce((s, e) => s + e[1], 0) || 1;
  let top = entries.slice(0, 4), other = entries.slice(4).reduce((s, e) => s + e[1], 0);
  if (entries.some(([k]) => k === "Other")) { top = top.filter(([k]) => k !== "Other"); other = entries.filter(([k]) => k === "Other").reduce((s, e) => s + e[1], other); }
  const groups = [...top.map(([k, v]) => [k, v]), ...(other > 0 ? [["Other", other]] : [])];
  const raw = groups.map(([, v]) => (v / tot) * 100), cnt = raw.map(Math.floor);
  let left = 100 - cnt.reduce((a, c) => a + c, 0);
  raw.map((v, i) => [v - Math.floor(v), i]).sort((a, b) => b[0] - a[0]).forEach(([, i]) => { if (left-- > 0) cnt[i]++; });
  let b = title(t, "languages"), idx = 0;
  const first = [];
  groups.forEach(([name], gi) => { first[gi] = idx; const lv = name === "Other" ? 0 : Math.max(1, 4 - gi); for (let k = 0; k < cnt[gi]; k++, idx++) { const x = 40 + (idx % 10) * 30, y = 96 + Math.floor(idx / 10) * 30; b += `<rect class="p ${D(idx * 0.03)} l${lv}" x="${x}" y="${y}" width="25" height="25" rx="4"${lv === 0 ? ` stroke="${t.border}" stroke-width="1.5"` : ""}/>`; } });
  groups.forEach(([name], gi) => { const y = 120 + gi * 46, lv = name === "Other" ? 0 : Math.max(1, 4 - gi), dl = first[gi] * 0.03;
    b += `<rect class="p ${D(dl)} l${lv}" x="372" y="${y - 16}" width="20" height="20" rx="4"${lv === 0 ? ` stroke="${t.border}" stroke-width="1.5"` : ""}/>`;
    b += txt(402, y, trunc(name, 10), { size: 20, fill: t.text, cls: `fd ${D(dl)}` }) + txt(W - 30, y, cnt[gi] + "%", { size: 20, fill: t.muted, anchor: "end", weight: 700, cls: `fd ${D(dl)}` }); });
  b += txt(40, 430, "each square is 1% of code", { size: 16, fill: t.muted });
  return { w: W, h: H, body: b, label: "Languages: " + groups.map(([n], i) => `${n} ${cnt[i]}%`).join(", "), P: 12 };
}

function cardStreak(t) {
  const W = 1280, H = 340, days = data.days.map((d) => ({ date: d.date, n: d.contributionCount })), maxc = Math.max(...days.map((d) => d.n), 1);
  const lvl = (n) => (n === 0 ? 0 : n / maxc < 0.25 ? 1 : n / maxc < 0.5 ? 2 : n / maxc < 0.75 ? 3 : 4);
  const off = new Date(days[0].date + "T00:00:00Z").getUTCDay();
  let longest = { len: 0, s: 0, e: -1 }, run = 0, rs = 0;
  days.forEach((d, i) => { if (d.n > 0) { if (run === 0) rs = i; run++; if (run > longest.len) longest = { len: run, s: rs, e: i }; } else run = 0; });
  let ce = days.length - 1; if (days[ce].n === 0) ce--; let cs = ce; while (cs >= 0 && days[cs].n > 0) cs--; cs++;
  const cur = ce >= cs ? ce - cs + 1 : 0, total = days.reduce((s, d) => s + d.n, 0);
  let b = title(t, "streak"), lastM = -9;
  days.forEach((d, i) => { const col = Math.floor((i + off) / 7), row = (i + off) % 7, x = 40 + col * 16, y = 96 + row * 16;
    const dt = new Date(d.date + "T00:00:00Z");
    if (row === 0 && dt.getUTCDate() <= 7 && col - lastM >= 4) { lastM = col; b += txt(x, 84, dt.toLocaleString("en-US", { month: "short", timeZone: "UTC" }), { size: 16, fill: t.muted }); }
    b += `<rect class="p ${D(col * 0.03)} l${lvl(d.n)}" x="${x}" y="${y}" width="13" height="13" rx="3"/>`; });
  const step = Math.min(0.12, 1.2 / Math.max(1, longest.len));
  for (let i = longest.s; i <= longest.e && longest.len > 0; i++) { const col = Math.floor((i + off) / 7), row = (i + off) % 7; b += `<rect class="p ${D(2 + (i - longest.s) * step)} hl" x="${40 + col * 16}" y="${96 + row * 16}" width="13" height="13" rx="3"/>`; }
  b += txt(40, 250, "less", { size: 16, fill: t.muted }) + [0, 1, 2, 3, 4].map((l, i) => `<rect class="l${l}" x="${92 + i * 20}" y="${237}" width="13" height="13" rx="3"/>`).join("") + txt(200, 250, "more", { size: 16, fill: t.muted });
  b += txt(40, 292, "outlined squares: longest streak", { size: 16, fill: t.muted });
  const blocks = [["total contributions", total.toLocaleString("en-US"), `${days[0].date} to ${days[days.length - 1].date}`],
    ["current streak", `${cur} ${cur === 1 ? "day" : "days"}`, cur ? `${days[cs].date} to ${days[ce].date}` : "no active streak"],
    ["longest streak", `${longest.len} ${longest.len === 1 ? "day" : "days"}`, longest.len ? `${days[longest.s].date} to ${days[longest.e].date}` : "no streak yet"]];
  blocks.forEach(([l, v, dts], i) => { const y = 96 + i * 82, dl = 0.8 + i * 0.5;
    b += txt(960, y, l, { size: 18, fill: t.muted, cls: `fd ${D(dl)}` }) + txt(960, y + 34, v, { size: 34, fill: t.text, weight: 700, cls: `fd ${D(dl)}` }) + txt(960, y + 58, dts, { size: 16, fill: t.muted, cls: `fd ${D(dl)}` }); });
  return { w: W, h: H, body: b, label: `Contribution streak: ${total} contributions, current streak ${cur} days, longest streak ${longest.len} days`, P: 14 };
}

function cardProjectsHead(t) {
  const W = 1280, H = 130; let b = title(t, "projects", 40, 62) + txt(40, 100, "Four repositories. Select a card to open it.", { size: 20, fill: t.muted });
  const r = prng(77);
  for (let i = 0; i < 20; i++) b += `<rect class="p ${D(i * 0.08)} l${Math.floor(r() * 5)}" x="${W - 40 - 20 * 18 + i * 18}" y="50" width="14" height="14" rx="3"/>`;
  return { w: W, h: H, body: b, label: "Projects", P: 12 };
}

function cardProject(t, pr, i) {
  const W = 630, H = 270; let b = txt(40, 66, trunc(pr.name, 20), { size: 28, fill: t.text, weight: 700, cls: `fd ${D(i * 0.15)}` });
  const r = prng(hash(pr.name));
  for (let k = 0; k < 8; k++) b += `<rect class="p ${D(0.2 + k * 0.08)} l${Math.floor(r() * 5)}" x="${W - 40 - 8 * 14 + k * 14}" y="46" width="10" height="10" rx="2"/>`;
  wrap(pr.description, 44).slice(0, 3).forEach((l, k) => (b += txt(40, 114 + k * 30, l, { size: 20, fill: t.text, cls: `fd ${D(0.4 + k * 0.1)}` })));
  b += `<rect class="p ${D(0.9)} l3" x="40" y="${H - 80}" width="16" height="16" rx="3"/>` + txt(66, H - 66, pr.language, { size: 20, fill: t.text, cls: `fd ${D(0.9)}` });
  let x = 40; pr.tags.slice(0, 3).forEach((tg, k) => { const wd = tg.length * 12 + 24; b += `<g class="fd ${D(1.1 + k * 0.15)}"><rect x="${x}" y="${H - 52}" width="${wd}" height="34" rx="6" class="l0"/>${txt(x + 12, H - 29, tg, { size: 20, fill: t.muted })}</g>`; x += wd + 10; });
  return { w: W, h: H, body: b, label: `${pr.name}: ${pr.description} (${pr.language})`, P: 12 };
}

function cardLink(t, ln, i) {
  const W = 300, H = 120; let b = `<rect class="p ${D(0.1)} l0" x="24" y="28" width="64" height="64" rx="10" stroke="${t.border}" stroke-width="1.5"/>`;
  b += `<g class="fd ${D(0.3)}" transform="translate(40 44) scale(1.333)">${iconSvg(ln.icon ?? ln.label, t)}</g>`;
  b += txt(108, 68, ln.label, { size: 22, fill: t.text, weight: 700, cls: `fd ${D(0.4)}` });
  const r = prng(hash(ln.label));
  for (let k = 0; k < 6; k++) b += `<rect class="p ${D(0.5 + k * 0.1)} l${1 + Math.floor(r() * 4)}" x="${108 + k * 16}" y="82" width="11" height="11" rx="2"/>`;
  return { w: W, h: H, body: b, label: `Link: ${ln.label}`, P: 11 };
}

function cardFooter(t) {
  const W = 1280, H = 240, cmd = "$ git push origin main", fs = 26, cw = fs * CW; let b = "";
  [...cmd].forEach((ch, i) => { if (ch !== " ") b += txt(40 + i * cw, 72, ch, { size: fs, fill: i === 0 ? t.levels[3] : t.text, cls: `fd ${D(i * 0.06)}` }); });
  const n = 44; for (let i = 0; i < n; i++) b += `<rect class="p ${D(1.5 + i * 0.04)} l${1 + Math.min(3, Math.floor((i * 4) / n))}" x="${40 + i * 27}" y="108" width="21" height="21" rx="4"/>`;
  b += txt(40, 196, "Everything up-to-date", { size: fs, fill: t.levels[4], weight: 700, cls: `fd ${D(3.4)}` });
  return { w: W, h: H, body: b, label: "git push origin main: Everything up-to-date", P: 12 };
}

/* ---------- build ---------- */
const builders = {
  header: cardHeader, about: cardAbout, stack: cardStack, stats: cardStats, languages: cardLangs, streak: cardStreak,
  "projects-head": cardProjectsHead, ...Object.fromEntries(cfg.projects.map((p, i) => [`project-${i + 1}`, (t) => cardProject(t, p, i)])),
  ...Object.fromEntries(cfg.links.map((l, i) => [`link-${i + 1}`, (t) => cardLink(t, l, i)])), footer: cardFooter,
};
for (const f of readdirSync(CARDS)) if (f.endsWith(".svg")) unlinkSync(path.join(CARDS, f));
const alts = {};
for (const [name, fn] of Object.entries(builders)) for (const t of themes) {
  const card = await fn(t); alts[name] = card.label;
  writeFileSync(path.join(CARDS, `${name}-${t.name}.svg`), await wrapSvg(card, t));
}

/* ---------- README ---------- */
const pic = (name, width, alt = alts[name]) => `<picture><source media="(prefers-color-scheme: dark)" srcset="profile/cards/${name}-dark.svg"><img src="profile/cards/${name}-light.svg" alt="${esc(alt)}" width="${width}"></picture>`;
const linked = (href, inner) => `<a href="${esc(href)}">${inner}</a>`;
const full = (n) => `<p align="center">${pic(n, "100%")}</p>`;
const readme = [
  full("header"), full("about"), full("stack"),
  `<p align="center">${pic("stats", "49%")} ${pic("languages", "49%")}</p>`,
  full("streak"), full("projects-head"),
  `<p align="center">${cfg.projects.slice(0, 2).map((p, i) => linked(p.url, pic(`project-${i + 1}`, "49%"))).join(" ")}</p>`,
  `<p align="center">${cfg.projects.slice(2, 4).map((p, i) => linked(p.url, pic(`project-${i + 3}`, "49%"))).join(" ")}</p>`,
  `<p align="center">${cfg.links.map((l, i) => linked(l.url, pic(`link-${i + 1}`, "23%"))).join(" ")}</p>`,
  full("footer"),
].join("\n\n") + "\n";
writeFileSync(path.join(ROOT, "README.md"), readme);

/* ---------- validate ---------- */
let bad = 0, total = 0;
for (const f of readdirSync(CARDS).filter((f) => f.endsWith(".svg"))) {
  total++;
  try { const m = await sharp(path.join(CARDS, f)).metadata(); if (!m.width) throw new Error("no size"); await sharp(path.join(CARDS, f)).png().toBuffer(); }
  catch (e) { bad++; console.error("INVALID", f, e.message); }
}
console.log(`${total} SVGs written, ${bad} invalid.`);
if (bad) process.exit(1);
