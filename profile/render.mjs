import { readFileSync, writeFileSync, existsSync } from "node:fs";

const read = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url)));
const c = read("./config.json");
const d = existsSync(new URL("./data.json", import.meta.url)) ? read("./data.json") : null;
const cell = (s) => String(s ?? "").replace(/\|/g, "\\|").replace(/</g, "&lt;").replace(/\s+/g, " ");

const out = [
  `# ${c.name}`,
  `**${c.headline}**  \n📍 ${c.location}`,
  Object.entries(c.links).map(([k, v]) => `[${k}](${v})`).join(" · "),
  `## About\n\n${c.summary}`,
  `## Technical Skills\n\n| Area | Technologies |\n|---|---|\n` +
    Object.entries(c.skills).map(([k, v]) => `| **${k}** | ${v.join(", ")} |`).join("\n"),
];

// Most starred first; ties keep the most recently pushed order.
const projects = (d?.projects ?? [])
  .filter((p) => p.name.toLowerCase() !== c.username.toLowerCase())
  .sort((a, b) => b.stars - a.stars)
  .slice(0, 4);
if (projects.length) out.push(`## Selected Projects\n\n| Project | Description | Language |\n|---|---|---|\n` +
  projects.map((p) => `| [${cell(p.name)}](${p.url}) | ${cell(p.description) || "—"} | ${cell(p.language) || "—"} |`).join("\n"));

if (d?.contributions !== undefined) out.push(`## GitHub Activity\n\n| Contributions (last year) | Public repositories | Pull requests | Stars |\n|:-:|:-:|:-:|:-:|\n| ${d.contributions} | ${d.repos} | ${d.pullRequests} | ${d.stars} |`);

writeFileSync(new URL("../README.md", import.meta.url), out.join("\n\n") + "\n");
