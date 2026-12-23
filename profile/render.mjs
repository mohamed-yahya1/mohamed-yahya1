import { readFileSync, writeFileSync, existsSync } from "node:fs";

const read = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url)));
const c = read("./config.json");
const d = existsSync(new URL("./data.json", import.meta.url)) ? read("./data.json") : null;
const cell = (s) => String(s ?? "").replace(/\|/g, "\\|").replace(/</g, "&lt;").replace(/\s+/g, " ");

const colors = ["FF3D77", "FFB300", "00B8FF", "00C48C", "A855F7"];
const esc = (s) => encodeURIComponent(s).replace(/-/g, "--");
const badge = (label, i) => `![${label}](https://img.shields.io/badge/${esc(label)}-${colors[i % colors.length]}?style=for-the-badge)`;
let n = 0;
const out = [
  `<p align="center"><img src="profile/banner.svg" alt="${c.name}, Full-Stack Developer" width="100%"></p>`,
  `## 👋 Hey, I'm ${c.name.split(" ")[0]}!`,
  `🚀 **I turn ideas into working web apps**, from the React screen to the SQL table.  \n📍 ${c.location}`,
  `## ⚡ My Toolbox`,
  Object.values(c.skills).flat().map((s) => badge(s, n++)).join(" "),
  `## 🤝 Let's Connect`,
  Object.entries(c.links).map(([k, v], i) => `[${badge(k, i)}](${v})`).join(" "),
];

// Most starred first; ties keep the most recently pushed order.
const projects = (d?.projects ?? [])
  .filter((p) => p.name.toLowerCase() !== c.username.toLowerCase())
  .sort((a, b) => b.stars - a.stars)
  .slice(0, 4);
if (projects.length) out.push(`## 🔥 Projects\n\n| Project | Description | Language |\n|---|---|---|\n` +
  projects.map((p) => `| [${cell(p.name)}](${p.url}) | ${cell(p.description) || "—"} | ${cell(p.language) || "—"} |`).join("\n"));

if (d?.contributions !== undefined) out.push(`## 📈 My Energy on GitHub\n\n| Contributions (last year) | Public repositories | Pull requests | Stars |\n|:-:|:-:|:-:|:-:|\n| ${d.contributions} | ${d.repos} | ${d.pullRequests} | ${d.stars} |`);

writeFileSync(new URL("../README.md", import.meta.url), out.join("\n\n") + "\n");
