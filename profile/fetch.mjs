import { readFileSync, writeFileSync } from "node:fs";

const { username } = JSON.parse(readFileSync(new URL("./config.json", import.meta.url)));
const token = process.env.GITHUB_TOKEN;
if (!token) { console.error("GITHUB_TOKEN is not set."); process.exit(1); }

const query = `query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes { name url description stargazerCount primaryLanguage { name } }
    }
    pullRequests { totalCount }
    contributionsCollection { contributionCalendar { totalContributions } }
  }
}`;

const res = await fetch("https://api.github.com/graphql", {
  method: "POST",
  headers: { Authorization: `bearer ${token}`, "User-Agent": "profile-readme" },
  body: JSON.stringify({ query, variables: { login: username } }),
});
const json = await res.json();
const u = json.data?.user;
if (!u || json.errors) { console.error(JSON.stringify(json).slice(0, 300)); process.exit(1); }
const repos = u.repositories.nodes;
writeFileSync(new URL("./data.json", import.meta.url), JSON.stringify({
  repos: u.repositories.totalCount,
  stars: repos.reduce((s, r) => s + r.stargazerCount, 0),
  pullRequests: u.pullRequests.totalCount,
  contributions: u.contributionsCollection.contributionCalendar.totalContributions,
  projects: repos.map((r) => ({ name: r.name, url: r.url, description: r.description, stars: r.stargazerCount, language: r.primaryLanguage?.name })),
}));
