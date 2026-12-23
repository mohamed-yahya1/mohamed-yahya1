import { readFileSync, writeFileSync, mkdirSync } from "node:fs";

const config = JSON.parse(readFileSync(new URL("./config.json", import.meta.url)));
const token = process.env.GITHUB_TOKEN;
if (!token) {
  console.log("GITHUB_TOKEN is not set. Cannot fetch your account data.");
  process.exit(1);
}

const query = `
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, privacy: PUBLIC) {
      totalCount
      nodes { stargazerCount languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
}`;

try {
  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { Authorization: `bearer ${token}`, "Content-Type": "application/json", "User-Agent": "profile-cards" },
    body: JSON.stringify({ query, variables: { login: config.username } }),
  });
  const json = await res.json();
  if (!res.ok || json.errors || !json.data?.user) {
    console.log("GitHub API error:", JSON.stringify(json.errors ?? json).slice(0, 300));
    process.exit(1);
  }
  const u = json.data.user;
  const repos = u.repositories.nodes;
  const langs = {};
  for (const r of repos) for (const e of r.languages.edges) langs[e.node.name] = (langs[e.node.name] ?? 0) + e.size;
  const days = u.contributionsCollection.contributionCalendar.weeks.flatMap((w) => w.contributionDays);
  const out = {
    fetchedAt: new Date().toISOString(),
    username: config.username,
    followers: u.followers.totalCount,
    repos: u.repositories.totalCount,
    stars: repos.reduce((s, r) => s + r.stargazerCount, 0),
    commits: u.contributionsCollection.totalCommitContributions,
    pullRequests: u.pullRequests.totalCount,
    issues: u.issues.totalCount,
    totalContributions: u.contributionsCollection.contributionCalendar.totalContributions,
    days,
    languages: langs,
  };
  mkdirSync(new URL("./data/", import.meta.url), { recursive: true });
  writeFileSync(new URL("./data/github.json", import.meta.url), JSON.stringify(out));
  console.log(`Saved ${days.length} days, ${out.repos} repos.`);
} catch (err) {
  console.log("Fetch failed:", err.message);
  process.exit(1);
}
