// Local preview: node profile/preview.mjs [--inline out.html] [--port 4173]
import { readFileSync, writeFileSync, existsSync } from "node:fs";
import { createServer } from "node:http";
import { fileURLToPath } from "node:url";
import path from "node:path";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const inlineOut = args.includes("--inline") ? args[args.indexOf("--inline") + 1] : null;
const port = args.includes("--port") ? +args[args.indexOf("--port") + 1] : 4173;
const WIDTH = 896; // GitHub README content width

function readmeFor(theme, inline) {
  const md = readFileSync(path.join(ROOT, "README.md"), "utf8");
  return md.replace(/<picture>[\s\S]*?<img src="([^"]+)" alt="([^"]*)" width="([^"]+)"><\/picture>/g, (_, src, alt, w) => {
    const file = src.replace("-light.svg", `-${theme}.svg`);
    const url = inline ? `data:image/svg+xml;base64,${readFileSync(path.join(ROOT, file)).toString("base64")}` : "/" + file;
    return `<img src="${url}" alt="${alt}" width="${w}">`;
  }).replace(/<a href="[^"]*">/g, '<a href="#" onclick="return false">');
}

function page(inline) {
  const panel = (theme) => `<section class="pane ${theme}"><h2>${theme}</h2><article class="md">${readmeFor(theme, inline)}</article></section>`;
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><title>Profile cards preview</title><meta name="claude:search" content="Preview of a GitHub profile README made of animated SVG square-grid cards. Shows every card in light and dark mode at GitHub README width, with a toggle. Looks like a contribution graph styled portfolio.">
<style>
:root{color-scheme:light dark;--bg:#e9ecef;--fg:#1f2328}
@media (prefers-color-scheme:dark){:root{--bg:#010409;--fg:#e6edf3}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
header{display:flex;gap:12px;align-items:center;padding:14px 20px;position:sticky;top:0;background:var(--bg);z-index:2;border-bottom:1px solid #8884}
button{font:inherit;padding:6px 14px;border-radius:8px;border:1px solid #8886;background:transparent;color:inherit;cursor:pointer}
button[aria-pressed=true]{background:#e1141a;border-color:#e1141a;color:#fff}
.wrap{display:flex;gap:24px;padding:24px 20px;overflow-x:auto;align-items:flex-start}
.pane{flex:0 0 ${WIDTH + 64}px;box-sizing:border-box;border-radius:10px;padding:0 32px 32px;border:1px solid #8885}
.pane h2{font-size:13px;font-weight:600;opacity:.6;margin:14px 0 8px}
.pane.light{background:#fff;color:#1f2328}.pane.dark{background:#0d1117;color:#e6edf3}
.md{width:${WIDTH}px;max-width:100%}.md p{margin:0 0 16px}.md img{vertical-align:top;max-width:100%}.md a{text-decoration:none}
body[data-view=light] .pane.dark,body[data-view=dark] .pane.light{display:none}
</style></head><body data-view="both">
<header><strong>README preview</strong><span style="opacity:.6">${WIDTH}px wide</span><span style="flex:1"></span>
<button data-v="both" aria-pressed="true">Both</button><button data-v="light" aria-pressed="false">Light</button><button data-v="dark" aria-pressed="false">Dark</button></header>
<div class="wrap">${panel("light")}${panel("dark")}</div>
<script>document.querySelectorAll("button[data-v]").forEach(b=>b.onclick=()=>{document.body.dataset.view=b.dataset.v;document.querySelectorAll("button[data-v]").forEach(x=>x.setAttribute("aria-pressed",x===b))})</script>
</body></html>`;
}

if (inlineOut) { writeFileSync(inlineOut, page(true)); console.log("Wrote", inlineOut); }
else {
  const types = { ".svg": "image/svg+xml", ".html": "text/html" };
  createServer((req, res) => {
    const u = decodeURIComponent(req.url.split("?")[0]);
    if (u === "/") { res.setHeader("content-type", "text/html"); return res.end(page(false)); }
    const f = path.join(ROOT, u);
    if (!f.startsWith(path.join(ROOT, "profile/cards")) || !existsSync(f)) { res.statusCode = 404; return res.end("not found"); }
    res.setHeader("content-type", types[path.extname(f)] ?? "application/octet-stream"); res.end(readFileSync(f));
  }).listen(port, () => console.log(`Preview: http://localhost:${port}`));
}
