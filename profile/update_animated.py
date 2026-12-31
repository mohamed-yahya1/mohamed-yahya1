#!/usr/bin/env python3
"""
Self-contained animated GitHub profile SVG generator.
Uses ONLY Python standard library so GitHub Actions runs it in <2 seconds with zero pip installs.
Generates dark & light theme animated SVGs + updates README.md dynamically.
"""
import argparse
import datetime
import json
import math
import os
import random
import urllib.request
import xml.etree.ElementTree as ET

USERNAME = os.environ.get("GITHUB_USER", "mohamed-yahya1")
PORTFOLIO_URL = "https://m-mahmoud.vercel.app/"
PORTFOLIO_DOMAIN = "m-mahmoud.vercel.app"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    bio
    location
    createdAt
    followers { totalCount }
    following { totalCount }
    repositories(first: 50, privacy: PUBLIC, isFork: false, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        name
        description
        url
        homepageUrl
        stargazerCount
        forkCount
        primaryLanguage { name }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
        updatedAt
      }
    }
    allRepos: repositories(ownerAffiliations: OWNER, isFork: false) {
      totalCount
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

DAILY_QUOTES = [
    ("First, solve the problem. Then, write the code.", "John Johnson"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Programs must be written for people to read, and only incidentally for machines to execute.", "Harold Abelson"),
    ("Simplicity is the soul of efficiency.", "Austin Freeman"),
    ("Talk is cheap. Show me the code.", "Linus Torvalds"),
    ("Code is like humor. When you have to explain it, it's bad.", "Cory House"),
    ("Before software can be reusable it first has to be usable.", "Ralph Johnson"),
    ("Clean code always looks like it was written by someone who cares.", "Robert C. Martin"),
    ("Stay curious, ship small, iterate fast, and never stop learning.", "Developer Mindset"),
    ("Every great system starts with a single working commit.", "Git Wisdom"),
    ("Debugging is twice as hard as writing the code in the first place.", "Brian Kernighan"),
    ("Good architecture makes the right thing easy and the wrong thing hard.", "Engineering Principle"),
    ("Consistency beats intensity — one commit a day compounds fast.", "Habit Log"),
    ("Focus on clarity first; clever tricks age poorly.", "Code Craft"),
]

PROJECTS = [
    {
        "file": "project-1",
        "name": "Faculty Data Management",
        "repo": "-Faculty-Data-Management-System-Project-C-",
        "url": "https://github.com/mohamed-yahya1/-Faculty-Data-Management-System-Project-C-",
        "demo": "",
        "desc": "Student &amp; course record management system built with C++.",
        "lang": "C++",
        "lang_color": "#A855F7",
        "tags": ["C++", "OOP", "CLI System"],
    },
    {
        "file": "project-2",
        "name": "Order Summary UI",
        "repo": "order-summary",
        "url": "https://github.com/mohamed-yahya1/order-summary",
        "demo": "https://order-summary-steel-gamma.vercel.app",
        "desc": "Responsive checkout card deployed live on Vercel.",
        "lang": "CSS",
        "lang_color": "#00F5A0",
        "tags": ["CSS3", "Responsive", "Vercel"],
    },
    {
        "file": "project-3",
        "name": "Load Page",
        "repo": "load-page",
        "url": "https://github.com/mohamed-yahya1/load-page",
        "demo": "",
        "desc": "Modern interactive loading experience crafted with clean HTML &amp; UI.",
        "lang": "HTML",
        "lang_color": "#FF6B35",
        "tags": ["HTML5", "Animation", "UI"],
    },
    {
        "file": "project-4",
        "name": "Fylo Data Storage",
        "repo": "fylo-data-storage",
        "url": "https://github.com/mohamed-yahya1/fylo-data-storage",
        "demo": "",
        "desc": "Responsive dark-themed storage dashboard card with crisp CSS layout.",
        "lang": "CSS",
        "lang_color": "#38BDF8",
        "tags": ["CSS3", "Layout", "Dark UI"],
    },
]

SOCIALS = [
    ("social-instagram", "INSTAGRAM", "@m.mahmoud4671", "#E1306C", "#FF8A00"),
    ("social-github", "GITHUB", "@mohamed-yahya1", "#FF2E4D", "#A855F7"),
    ("social-linkedin", "LINKEDIN", "Mohamed Mahmoud", "#0A66C2", "#00E5FF"),
    ("social-email", "EMAIL", "mohamed.m.yahya12", "#00C896", "#FFB800"),
]

THEMES = {
    "dark": {
        "bg": "#0C0709",
        "bg2": "#160B0E",
        "card": "#130A0D",
        "card_elev": "#1B0F13",
        "border": "#321A20",
        "text": "#FFF4F2",
        "muted": "#B59A9E",
        "accent": "#FF2E4D",
        "accent2": "#FF6B4A",
        "cyan": "#00E5FF",
        "gold": "#FFB800",
        "green": "#00F5A0",
        "purple": "#A855F7",
        "grid": "#2A151B",
        "wave1": "#FF2E4D",
        "wave2": "#A855F7",
        "wave3": "#00E5FF",
        "pill_bg": "#1D1014",
        "term_bar": "#1A0D11",
    },
    "light": {
        "bg": "#FFF6F3",
        "bg2": "#FDEAE4",
        "card": "#FFFFFF",
        "card_elev": "#FFF1EC",
        "border": "#EFCFC9",
        "text": "#1E0B0E",
        "muted": "#6E5255",
        "accent": "#D91432",
        "accent2": "#EA580C",
        "cyan": "#0284C7",
        "gold": "#D97706",
        "green": "#059669",
        "purple": "#7C3AED",
        "grid": "#F2DDD8",
        "wave1": "#E11432",
        "wave2": "#7C3AED",
        "wave3": "#0284C7",
        "pill_bg": "#FFF2EE",
        "term_bar": "#F8E5DF",
    },
}

FONT_SANS = "'Segoe UI', 'Ubuntu', system-ui, -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Fira Code', 'Cascadia Code', ui-monospace, Menlo, Consolas, monospace"


def esc(s: str) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def load_json_any_encoding(path: str) -> dict:
    with open(path, "rb") as f:
        raw_bytes = f.read()
    if raw_bytes.startswith(b"\xff\xfe") or raw_bytes.startswith(b"\xfe\xff"):
        return json.loads(raw_bytes.decode("utf-16"))
    return json.loads(raw_bytes.decode("utf-8-sig"))


def fetch_graphql(token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "mohamed-yahya1-profile-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data


def compute_stats(raw_stats: dict) -> dict:
    user = raw_stats["data"]["user"]
    cc = user["contributionsCollection"]
    calendar = cc["contributionCalendar"]
    weeks = calendar["weeks"]

    all_days = []
    for w in weeks:
        for d in w["contributionDays"]:
            all_days.append((d["date"], int(d["contributionCount"])))
    all_days.sort(key=lambda x: x[0])

    longest_streak = 0
    cur = 0
    for _, cnt in all_days:
        if cnt > 0:
            cur += 1
            if cur > longest_streak:
                longest_streak = cur
        else:
            cur = 0

    current_streak = 0
    for i in range(len(all_days) - 1, -1, -1):
        if all_days[i][1] > 0:
            current_streak += 1
        elif i == len(all_days) - 1:
            continue
        else:
            break

    lang_bytes = {}
    total_bytes = 0
    for r in user["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            size = int(e["size"])
            lang_bytes[name] = lang_bytes.get(name, 0) + size
            total_bytes += size

    lang_colors = {
        "JavaScript": "#F7DF1E",
        "CSS": "#38BDF8",
        "HTML": "#FF6B35",
        "C++": "#A855F7",
        "TypeScript": "#3178C6",
        "Python": "#22C55E",
        "C#": "#9B4F96",
    }

    langs_sorted = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)
    languages = [
        {
            "name": name,
            "pct": round(100.0 * size / total_bytes, 1) if total_bytes > 0 else 0.0,
            "color": lang_colors.get(name, "#FF5A5E"),
        }
        for name, size in langs_sorted[:4]
    ]

    created_year = int(user["createdAt"][:4])
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    # Egypt standard offset UTC+2
    now_cairo = now_utc + datetime.timedelta(hours=2)
    years_active = max(1, now_cairo.year - created_year)

    return {
        "total_contribs": int(calendar["totalContributions"]),
        "public_commits": int(cc["totalCommitContributions"]),
        "public_prs": int(cc["totalPullRequestContributions"]),
        "public_issues": int(cc["totalIssueContributions"]),
        "restricted_contribs": int(cc.get("restrictedContributionsCount", 0)),
        "public_repos": int(user["repositories"]["totalCount"]),
        "all_repos": int(user["allRepos"]["totalCount"]),
        "followers": int(user["followers"]["totalCount"]),
        "longest_streak": longest_streak,
        "current_streak": current_streak,
        "languages": languages,
        "created_year": created_year,
        "years_active": years_active,
        "year": now_cairo.year,
        "date_str": now_cairo.strftime("%Y-%m-%d"),
        "day_of_year": now_cairo.timetuple().tm_yday,
    }


# ---------------------------------------------------------
# 1. HERO BANNER (1200 x 360)
# ---------------------------------------------------------
def make_hero(s: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    rng = random.Random(42)
    particles = []
    p_colors = [t["accent"], t["cyan"], t["gold"], t["purple"], t["accent2"]]
    for i in range(28):
        cx = rng.randint(40, 1160)
        cy = rng.randint(35, 290)
        r = rng.uniform(1.8, 4.4)
        col = p_colors[i % len(p_colors)]
        dur = rng.uniform(4.2, 8.8)
        delay = rng.uniform(-8.0, 0.0)
        dy = rng.randint(24, 58)
        particles.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="{col}" opacity="0">'
            f'<animate attributeName="cy" values="{cy};{cy-dy};{cy-dy-15}" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.85;0.55;0" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
            f'</circle>'
        )

    grid_lines = []
    for x in range(0, 1240, 60):
        grid_lines.append(f'<line x1="{x}" y1="0" x2="{x}" y2="360" stroke="{t["grid"]}" stroke-width="1"/>')
    for y in range(0, 420, 45):
        grid_lines.append(f'<line x1="0" y1="{y}" x2="1200" y2="{y}" stroke="{t["grid"]}" stroke-width="1"/>')

    phrases = [
        ("Computer Science Student @ Egypt", t["cyan"]),
        ("Full-Stack Web Dev · React · C# / .NET", t["accent2"]),
        ("AI &amp; Software Development Enthusiast", t["gold"]),
        ("Building Fast, Clean &amp; Interactive Apps", t["green"]),
    ]
    total_cycle = 16
    phrase_els = []
    for idx, (text, col) in enumerate(phrases):
        t0 = idx / len(phrases)
        t1 = t0 + 0.04
        t2 = t0 + 0.19
        t3 = t0 + 0.23
        key_times = f"0;{t0:.3f};{t1:.3f};{t2:.3f};{t3:.3f};1"
        phrase_els.append(
            f'<text x="72" y="224" font-family="{FONT_MONO}" font-size="22" font-weight="600" fill="{col}" opacity="0">'
            f'&gt; {text}<tspan fill="{t["accent"]}">_</tspan>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{key_times}" dur="{total_cycle}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="236;236;224;224;212;212" keyTimes="{key_times}" dur="{total_cycle}s" repeatCount="indefinite"/>'
            f'</text>'
        )

    def wave_path(y_base, amp, phase=0):
        pts = [f"M 0 {y_base}"]
        for x in range(0, 2401, 100):
            y = y_base + amp * math.sin((x / 1200.0) * 2 * math.pi * 2 + phase)
            pts.append(f"L {x} {y:.1f}")
        pts.append("L 2400 360 L 0 360 Z")
        return " ".join(pts)

    w1 = wave_path(305, 16, 0)
    w2 = wave_path(316, 14, 1.8)
    w3 = wave_path(328, 12, 3.6)

    hud = f'''
    <g transform="translate(970,160)">
      <circle r="112" fill="none" stroke="{t["accent"]}" stroke-opacity="0.22" stroke-width="1.5" stroke-dasharray="10 8">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="22s" repeatCount="indefinite"/>
      </circle>
      <circle r="90" fill="none" stroke="{t["cyan"]}" stroke-opacity="0.32" stroke-width="2" stroke-dasharray="44 18 8 18">
        <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="14s" repeatCount="indefinite"/>
      </circle>
      <circle r="68" fill="none" stroke="{t["purple"]}" stroke-opacity="0.4" stroke-width="1.5" stroke-dasharray="6 6">
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="10s" repeatCount="indefinite"/>
      </circle>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="8s" repeatCount="indefinite"/>
        <circle cx="90" cy="0" r="6" fill="{t["cyan"]}"/>
        <circle cx="90" cy="0" r="11" fill="{t["cyan"]}" opacity="0.25">
          <animate attributeName="r" values="8;14;8" dur="1.8s" repeatCount="indefinite"/>
        </circle>
      </g>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="12s" repeatCount="indefinite"/>
        <circle cx="112" cy="0" r="5" fill="{t["accent"]}"/>
        <circle cx="-112" cy="0" r="4" fill="{t["gold"]}"/>
      </g>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="6s" repeatCount="indefinite"/>
        <circle cx="0" cy="-68" r="4.5" fill="{t["green"]}"/>
      </g>
      <circle r="48" fill="{t["card_elev"]}" stroke="{t["border"]}" stroke-width="2"/>
      <circle r="48" fill="url(#coreGlow)" opacity="0.65">
        <animate attributeName="opacity" values="0.35;0.75;0.35" dur="3s" repeatCount="indefinite"/>
      </circle>
      <text y="-6" text-anchor="middle" font-family="{FONT_MONO}" font-size="26" font-weight="800" fill="{t["text"]}">&lt;/&gt;</text>
      <text y="18" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["accent"]}" letter-spacing="1.5">DEV MODE</text>
    </g>
    '''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 360" width="1200" height="360" role="img" aria-label="Mohamed Mahmoud — Animated Developer Banner">
  <defs>
    <clipPath id="cardClip"><rect width="1200" height="360" rx="22"/></clipPath>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="{t["bg"]}"/>
      <stop offset="55%" stop-color="{t["bg2"]}"/>
      <stop offset="100%" stop-color="{t["bg"]}"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}">
        <animate attributeName="stop-color" values="{t["accent"]};{t["gold"]};{t["cyan"]};{t["purple"]};{t["accent"]}" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="50%" stop-color="{t["accent2"]}">
        <animate attributeName="stop-color" values="{t["accent2"]};{t["cyan"]};{t["purple"]};{t["accent"]};{t["accent2"]}" dur="8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="{t["cyan"]}">
        <animate attributeName="stop-color" values="{t["cyan"]};{t["purple"]};{t["accent"]};{t["gold"]};{t["cyan"]}" dur="8s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
    <radialGradient id="orb1" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orb2" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["cyan"]}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="orb3" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["purple"]}" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="{t["purple"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="coreGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0.5"/>
      <stop offset="100%" stop-color="{t["accent"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sweepGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <style>
      .wave1 {{ animation: wmove 9s linear infinite; }}
      .wave2 {{ animation: wmove 13s linear infinite reverse; }}
      .wave3 {{ animation: wmove 7s linear infinite; }}
      .grid-slide {{ animation: gslide 10s linear infinite; }}
      .border-beam {{ stroke-dasharray: 220 2900; animation: bbeam 7s linear infinite; }}
      @keyframes wmove {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-1200px); }} }}
      @keyframes gslide {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-45px); }} }}
      @keyframes bbeam {{ from {{ stroke-dashoffset: 3120; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <g clip-path="url(#cardClip)">
    <rect width="1200" height="360" fill="url(#bgGrad)"/>
    <g class="grid-slide" opacity="0.55">{''.join(grid_lines)}</g>
    <ellipse cx="220" cy="110" rx="280" ry="180" fill="url(#orb1)">
      <animate attributeName="cx" values="220;340;220" dur="11s" repeatCount="indefinite"/>
      <animate attributeName="cy" values="110;160;110" dur="9s" repeatCount="indefinite"/>
    </ellipse>
    <ellipse cx="980" cy="130" rx="260" ry="200" fill="url(#orb2)">
      <animate attributeName="cx" values="980;880;980" dur="12s" repeatCount="indefinite"/>
      <animate attributeName="cy" values="130;90;130" dur="10s" repeatCount="indefinite"/>
    </ellipse>
    <ellipse cx="620" cy="240" rx="300" ry="140" fill="url(#orb3)">
      <animate attributeName="rx" values="260;340;260" dur="8s" repeatCount="indefinite"/>
    </ellipse>
    {''.join(particles)}
    <g transform="translate(72,46)">
      <rect width="268" height="32" rx="16" fill="{t["pill_bg"]}" stroke="{t["border"]}" stroke-width="1.2"/>
      <circle cx="20" cy="16" r="5" fill="{t["green"]}">
        <animate attributeName="opacity" values="1;0.35;1" dur="1.5s" repeatCount="indefinite"/>
      </circle>
      <circle cx="20" cy="16" r="5" fill="none" stroke="{t["green"]}" stroke-width="1.5">
        <animate attributeName="r" values="5;11;5" dur="1.5s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.8;0;0.8" dur="1.5s" repeatCount="indefinite"/>
      </circle>
      <text x="36" y="21" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["text"]}" letter-spacing="1.2">ONLINE · @MOHAMED-YAHYA1</text>
    </g>
    <text x="72" y="136" font-family="{FONT_SANS}" font-size="58" font-weight="900" fill="url(#titleGrad)" letter-spacing="1.5">MOHAMED</text>
    <text x="72" y="186" font-family="{FONT_SANS}" font-size="50" font-weight="900" fill="{t["text"]}" letter-spacing="2">MAHMOUD</text>
    {''.join(phrase_els)}
    <g transform="translate(72,252)">
      <rect width="128" height="32" rx="10" fill="{t["pill_bg"]}" stroke="{t["accent"]}" stroke-opacity="0.55" stroke-width="1.2"/>
      <text x="64" y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{t["text"]}">&#x1F4CD; Egypt</text>
    </g>
    <g transform="translate(212,252)">
      <rect width="186" height="32" rx="10" fill="{t["pill_bg"]}" stroke="{t["cyan"]}" stroke-opacity="0.55" stroke-width="1.2"/>
      <text x="93" y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{t["text"]}">&#x26A1; {s["total_contribs"]} Contribs/yr</text>
    </g>
    <g transform="translate(410,252)">
      <rect width="180" height="32" rx="10" fill="{t["pill_bg"]}" stroke="{t["gold"]}" stroke-opacity="0.55" stroke-width="1.2"/>
      <text x="90" y="21" text-anchor="middle" font-family="{FONT_MONO}" font-size="13" font-weight="700" fill="{t["text"]}">&#x1F525; {s["longest_streak"]}d Best Streak</text>
    </g>
    {hud}
    <path class="wave2" d="{w2}" fill="{t["wave2"]}" fill-opacity="0.22"/>
    <path class="wave1" d="{w1}" fill="{t["wave1"]}" fill-opacity="0.30"/>
    <path class="wave3" d="{w3}" fill="{t["wave3"]}" fill-opacity="0.20"/>
    <rect x="-260" y="0" width="220" height="360" fill="url(#sweepGrad)" transform="skewX(-20)">
      <animate attributeName="x" values="-280;1500;1500" keyTimes="0;0.42;1" dur="6.5s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="1" y="1" width="1198" height="358" rx="22" fill="none" stroke="{t["border"]}" stroke-width="1.6"/>
  <rect class="border-beam" x="1" y="1" width="1198" height="358" rx="22" fill="none" stroke="url(#titleGrad)" stroke-width="2.5"/>
</svg>'''


# ---------------------------------------------------------
# 2. NEON PULSE DIVIDER (1200 x 36)
# ---------------------------------------------------------
def make_divider(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 36" width="1200" height="36" role="img" aria-label="Animated divider">
  <defs>
    <linearGradient id="dl" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["accent"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["cyan"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="dr" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["purple"]}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t["cyan"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["gold"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <line x1="20" y1="18" x2="1180" y2="18" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="-220" y="16.5" width="260" height="3" rx="1.5" fill="url(#dl)">
    <animate attributeName="x" values="-260;1240" dur="3.4s" repeatCount="indefinite"/>
  </rect>
  <rect x="1200" y="16.5" width="260" height="3" rx="1.5" fill="url(#dr)">
    <animate attributeName="x" values="1240;-260" dur="4.2s" repeatCount="indefinite"/>
  </rect>
  <g transform="translate(600,18)">
    <rect x="-7" y="-7" width="14" height="14" rx="2" fill="{t["accent"]}" transform="rotate(45)">
      <animateTransform attributeName="transform" type="rotate" values="45;225;405" dur="4s" repeatCount="indefinite"/>
    </rect>
    <circle r="11" fill="none" stroke="{t["cyan"]}" stroke-width="1.5" opacity="0.7">
      <animate attributeName="r" values="8;16;8" dur="2.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.85;0.1;0.85" dur="2.2s" repeatCount="indefinite"/>
    </circle>
  </g>
</svg>'''


# ---------------------------------------------------------
# 3. LIVE ANIMATED TERMINAL ABOUT ME (1200 x 300)
# ---------------------------------------------------------
def make_terminal(s: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    lines = [
        ("mohamed@egypt:~$ ", "whoami", "Mohamed Mahmoud (@mohamed-yahya1)", t["cyan"]),
        ("mohamed@egypt:~$ ", "cat role.txt", "CS Student | Full-Stack Developer | AI Enthusiast", t["accent2"]),
        ("mohamed@egypt:~$ ", "cat stack.json", "React · JS · TS · C#/.NET · SQL Server · Python · C++", t["gold"]),
        ("mohamed@egypt:~$ ", "cat focus.md", "Building fast web apps, smart tools &amp; interactive UIs", t["green"]),
        ("mohamed@egypt:~$ ", "echo $STATUS", "Always learning, experimenting &amp; shipping code &#x1F680;", t["purple"]),
    ]
    rows_svg = []
    start_y = 92
    step_y = 38
    cycle = 14.0
    for i, (prompt, cmd, val, col) in enumerate(lines):
        y = start_y + i * step_y
        reveal_t = 0.05 + i * 0.11
        kt = f"0;{reveal_t:.3f};{reveal_t+0.03:.3f};0.92;0.98;1"
        rows_svg.append(f'''
        <g opacity="0">
          <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{cycle}s" repeatCount="indefinite"/>
          <text x="36" y="{y}" font-family="{FONT_MONO}" font-size="16" font-weight="700" fill="{t["green"]}">{prompt}<tspan fill="{t["text"]}">{cmd}</tspan></text>
          <text x="380" y="{y}" font-family="{FONT_MONO}" font-size="16" font-weight="600" fill="{col}">&#x2192; {val}</text>
        </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" width="1200" height="300" role="img" aria-label="Animated Terminal About Me">
  <defs>
    <clipPath id="termClip"><rect width="1200" height="300" rx="18"/></clipPath>
    <linearGradient id="tbarGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}"/>
      <stop offset="50%" stop-color="{t["purple"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}"/>
    </linearGradient>
    <style>
      .scan {{ animation: scan 5s linear infinite; }}
      .blink {{ animation: bl 1s steps(2, start) infinite; }}
      @keyframes scan {{ from {{ transform: translateY(0); }} to {{ transform: translateY(256px); }} }}
      @keyframes bl {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>
  <g clip-path="url(#termClip)">
    <rect width="1200" height="300" fill="{t["card"]}"/>
    <rect width="1200" height="44" fill="{t["term_bar"]}"/>
    <line x1="0" y1="44" x2="1200" y2="44" stroke="{t["border"]}" stroke-width="1.2"/>
    <circle cx="28" cy="22" r="6.5" fill="#FF5F56"/>
    <circle cx="50" cy="22" r="6.5" fill="#FFBD2E"/>
    <circle cx="72" cy="22" r="6.5" fill="#27C93F"/>
    <text x="600" y="27" text-anchor="middle" font-family="{FONT_MONO}" font-size="14" font-weight="700" fill="{t["muted"]}">mohamed-yahya1 — zsh — live session</text>
    <g transform="translate(1078,12)">
      <circle cx="8" cy="10" r="4" fill="{t["green"]}">
        <animate attributeName="opacity" values="1;0.25;1" dur="1.4s" repeatCount="indefinite"/>
      </circle>
      <text x="20" y="14" font-family="{FONT_MONO}" font-size="12" font-weight="700" fill="{t["green"]}">ACTIVE</text>
    </g>
    <rect class="scan" x="0" y="44" width="1200" height="3" fill="{t["cyan"]}" opacity="0.16"/>
    {''.join(rows_svg)}
    <text x="36" y="276" font-family="{FONT_MONO}" font-size="16" font-weight="700" fill="{t["green"]}">mohamed@egypt:~$ <tspan class="blink" fill="{t["accent"]}">&#x2588;</tspan></text>
    <text x="1164" y="276" text-anchor="end" font-family="{FONT_MONO}" font-size="12.5" fill="{t["muted"]}">Cairo, Egypt · Updated {s["date_str"]}</text>
    <rect x="0" y="296" width="1200" height="4" fill="url(#tbarGrad)"/>
  </g>
  <rect x="1" y="1" width="1198" height="298" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
</svg>'''


# ---------------------------------------------------------
# 4. DUAL-ROW INFINITE TECH MARQUEE (1200 x 172)
# ---------------------------------------------------------
def make_stack(theme_name: str) -> str:
    t = THEMES[theme_name]
    row1 = [
        ("React", "#00D8FF"),
        ("JavaScript", "#F7DF1E"),
        ("TypeScript", "#3178C6"),
        ("HTML5", "#FF6B35"),
        ("CSS3", "#38BDF8"),
        ("UI / UX", "#FF2E88"),
        ("Tailwind", "#06B6D4"),
    ]
    row2 = [
        ("C#", "#A855F7"),
        (".NET", "#8B5CF6"),
        ("SQL Server", "#FF4D4D"),
        ("MySQL", "#0096C7"),
        ("Python", "#22C55E"),
        ("C++", "#60A5FA"),
        ("Networking", "#FFB800"),
        ("AI / ML", "#00F5A0"),
    ]

    def build_row(items, y, direction_class):
        x = 0
        pills = []
        gap = 18
        for label, col in items:
            w = max(130, len(label) * 11 + 58)
            pills.append(
                f'<g transform="translate({x},{y})">'
                f'<rect width="{w}" height="44" rx="22" fill="{t["card_elev"]}" stroke="{col}" stroke-opacity="0.65" stroke-width="1.5"/>'
                f'<circle cx="24" cy="22" r="5.5" fill="{col}">'
                f'<animate attributeName="opacity" values="1;0.45;1" dur="2.6s" begin="-{(x % 200)/100:.1f}s" repeatCount="indefinite"/>'
                f'</circle>'
                f'<text x="40" y="27.5" font-family="{FONT_MONO}" font-size="15.5" font-weight="700" fill="{t["text"]}">{esc(label)}</text>'
                f'</g>'
            )
            x += w + gap
        total_w = x
        body = "".join(pills)
        return total_w, f'<g class="{direction_class}">{body}<g transform="translate({total_w},0)">{body}</g><g transform="translate({total_w*2},0)">{body}</g></g>'

    w1, r1_svg = build_row(row1, 52, "mq-left")
    w2, r2_svg = build_row(row2, 108, "mq-right")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 172" width="1200" height="172" role="img" aria-label="Animated Tech Stack Marquee">
  <defs>
    <clipPath id="mqClip"><rect width="1200" height="172" rx="18"/></clipPath>
    <linearGradient id="fadeL" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["card"]}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t["card"]}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fadeR" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["card"]}" stop-opacity="0"/>
      <stop offset="100%" stop-color="{t["card"]}" stop-opacity="1"/>
    </linearGradient>
    <style>
      .mq-left {{ animation: mql 22s linear infinite; }}
      .mq-right {{ animation: mqr 26s linear infinite; }}
      @keyframes mql {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-{w1}px); }} }}
      @keyframes mqr {{ from {{ transform: translateX(-{w2}px); }} to {{ transform: translateX(0); }} }}
    </style>
  </defs>
  <g clip-path="url(#mqClip)">
    <rect width="1200" height="172" fill="{t["card"]}"/>
    <text x="32" y="32" font-family="{FONT_MONO}" font-size="13.5" font-weight="800" fill="{t["accent"]}" letter-spacing="2">&#x26A1; TECH ARSENAL &amp; TOOLS</text>
    <text x="1168" y="32" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t["muted"]}">FULL-STACK · DATA · CS</text>
    {r1_svg}
    {r2_svg}
    <rect x="0" y="42" width="110" height="130" fill="url(#fadeL)"/>
    <rect x="1090" y="42" width="110" height="130" fill="url(#fadeR)"/>
  </g>
  <rect x="1" y="1" width="1198" height="170" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
</svg>'''


# ---------------------------------------------------------
# 5. CURRENTLY BUILDING & LEARNING ROADMAP (1200 x 244)
# ---------------------------------------------------------
def make_roadmap(theme_name: str) -> str:
    t = THEMES[theme_name]
    tracks = [
        ("Full-Stack Web", "React · JavaScript · TypeScript · Tailwind", "SHIPPING", 86, t["cyan"]),
        ("Backend & Data", "C# · .NET · SQL Server · MySQL", "BUILDING", 74, t["purple"]),
        ("AI & Python", "Python Libraries · Automation · ML Basics", "EXPLORING", 62, t["green"]),
        ("CS Core", "C++ · Data Structures · Networking", "GROWING", 79, t["gold"]),
    ]
    rows = []
    positions = [(26, 68), (612, 68), (26, 154), (612, 154)]
    bar_w = 510
    for idx, ((title, sub, status, pct, col), (x, y)) in enumerate(zip(tracks, positions)):
        fill_w = bar_w * (pct / 100.0)
        rows.append(f'''
        <g transform="translate({x},{y})">
          <rect width="562" height="72" rx="14" fill="{t["card_elev"]}" stroke="{t["border"]}" stroke-width="1.2"/>
          <circle cx="22" cy="24" r="5" fill="{col}">
            <animate attributeName="opacity" values="1;0.3;1" dur="1.9s" begin="{idx*0.25:.2f}s" repeatCount="indefinite"/>
          </circle>
          <text x="36" y="29" font-family="{FONT_SANS}" font-size="16" font-weight="800" fill="{t["text"]}">{esc(title)}</text>
          <rect x="448" y="13" width="90" height="22" rx="11" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-opacity="0.55" stroke-width="1"/>
          <text x="493" y="28" text-anchor="middle" font-family="{FONT_MONO}" font-size="10.5" font-weight="800" fill="{col}">{status}</text>
          <text x="26" y="48" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{esc(sub)}</text>
          <text x="536" y="48" text-anchor="end" font-family="{FONT_MONO}" font-size="12" font-weight="800" fill="{col}">{pct}%</text>
          <rect x="26" y="55" width="{bar_w}" height="8" rx="4" fill="{t["card"]}"/>
          <rect x="26" y="55" width="0" height="8" rx="4" fill="{col}">
            <animate attributeName="width" values="0;{fill_w:.1f};{fill_w:.1f};0" keyTimes="0;0.26;0.88;1" dur="8s" begin="{idx*0.3:.2f}s" repeatCount="indefinite"/>
          </rect>
        </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 246" width="1200" height="246" role="img" aria-label="Currently Building and Learning Roadmap">
  <defs>
    <linearGradient id="rmg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["cyan"]}"/>
      <stop offset="50%" stop-color="{t["accent"]}"/>
      <stop offset="100%" stop-color="{t["gold"]}"/>
    </linearGradient>
    <style>
      .rbeam {{ stroke-dasharray: 200 2700; animation: rb 7.5s linear infinite; }}
      @keyframes rb {{ from {{ stroke-dashoffset: 2900; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <rect width="1200" height="246" rx="18" fill="{t["card"]}"/>
  <rect x="1" y="1" width="1198" height="244" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect class="rbeam" x="1" y="1" width="1198" height="244" rx="18" fill="none" stroke="url(#rmg)" stroke-width="2.2"/>
  <text x="28" y="40" font-family="{FONT_MONO}" font-size="14" font-weight="800" fill="{t["green"]}" letter-spacing="1.8">&#x1F680; CURRENTLY BUILDING &amp; LEARNING</text>
  <text x="1172" y="40" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t["muted"]}">GOAL: OPEN SOURCE · INTERNSHIPS · FULL-STACK APPS</text>
  {''.join(rows)}
</svg>'''


# ---------------------------------------------------------
# 6. STATS DASHBOARD (585 x 258)
# ---------------------------------------------------------
def make_stats(s: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    metrics = [
        ("CONTRIBUTIONS", str(s["total_contribs"]), "last 365 days", t["accent"], min(0.95, max(0.25, s["total_contribs"] / 1000.0))),
        ("REPOSITORIES", str(s["all_repos"]), f"{s['public_repos']} public", t["cyan"], min(0.92, max(0.25, s["all_repos"] / 45.0))),
        ("LONGEST STREAK", f"{s['longest_streak']}d", f"now: {s['current_streak']}d", t["gold"], min(0.92, max(0.22, s["longest_streak"] / 20.0))),
        ("PUBLIC PRs", str(s["public_prs"]), f"{s['public_commits']} pub commits", t["green"], min(0.9, max(0.28, (s["public_commits"] + s["public_prs"] * 5) / 60.0))),
    ]
    cards = []
    positions = [(22, 66), (298, 66), (22, 158), (298, 158)]
    circ = 2 * math.pi * 23
    for idx, ((label, val, sub, col, ratio), (x, y)) in enumerate(zip(metrics, positions)):
        target_off = circ * (1 - ratio)
        cards.append(f'''
        <g transform="translate({x},{y})">
          <rect width="264" height="78" rx="14" fill="{t["card_elev"]}" stroke="{t["border"]}" stroke-width="1.2"/>
          <circle cx="42" cy="39" r="23" fill="none" stroke="{t["border"]}" stroke-width="5"/>
          <circle cx="42" cy="39" r="23" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round"
                  stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 42 39)">
            <animate attributeName="stroke-dashoffset"
                     values="{circ:.1f};{target_off:.1f};{target_off:.1f};{circ:.1f}"
                     keyTimes="0;0.25;0.85;1" dur="7s" begin="{idx*0.35:.2f}s" repeatCount="indefinite"/>
          </circle>
          <circle cx="42" cy="39" r="6" fill="{col}">
            <animate attributeName="r" values="4.5;7.5;4.5" dur="2.2s" begin="{idx*0.4:.2f}s" repeatCount="indefinite"/>
          </circle>
          <text x="80" y="29" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["muted"]}" letter-spacing="1">{label}</text>
          <text x="80" y="55" font-family="{FONT_SANS}" font-size="26" font-weight="900" fill="{t["text"]}">{val}</text>
          <text x="250" y="55" text-anchor="end" font-family="{FONT_MONO}" font-size="11" fill="{col}">{sub}</text>
        </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 585 258" width="585" height="258" role="img" aria-label="GitHub Stats Card">
  <defs>
    <linearGradient id="sg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}"/>
      <stop offset="100%" stop-color="{t["cyan"]}"/>
    </linearGradient>
    <style>
      .sbeam {{ stroke-dasharray: 140 1600; animation: sb 6s linear infinite; }}
      @keyframes sb {{ from {{ stroke-dashoffset: 1740; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <rect width="585" height="258" rx="18" fill="{t["card"]}"/>
  <rect x="1" y="1" width="583" height="256" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect class="sbeam" x="1" y="1" width="583" height="256" rx="18" fill="none" stroke="url(#sg)" stroke-width="2.2"/>
  <text x="24" y="38" font-family="{FONT_MONO}" font-size="14" font-weight="800" fill="{t["accent"]}" letter-spacing="1.6">&#x1F4CA; GITHUB METRICS</text>
  <text x="561" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">AUTO-SYNC · {s["year"]}</text>
  {''.join(cards)}
</svg>'''


# ---------------------------------------------------------
# 7. LANGUAGES CARD (585 x 258)
# ---------------------------------------------------------
def make_languages(s: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    bars = []
    start_y = 74
    step_y = 44
    max_w = 532
    for idx, lang in enumerate(s["languages"]):
        y = start_y + idx * step_y
        bw = max(14, max_w * (lang["pct"] / 100.0))
        col = lang["color"]
        bars.append(f'''
        <g transform="translate(26,{y})">
          <circle cx="6" cy="0" r="5" fill="{col}">
            <animate attributeName="opacity" values="1;0.45;1" dur="2.1s" begin="{idx*0.3:.2f}s" repeatCount="indefinite"/>
          </circle>
          <text x="20" y="5" font-family="{FONT_MONO}" font-size="14.5" font-weight="700" fill="{t["text"]}">{esc(lang["name"])}</text>
          <text x="532" y="5" text-anchor="end" font-family="{FONT_MONO}" font-size="14" font-weight="800" fill="{col}">{lang["pct"]:.1f}%</text>
          <rect x="0" y="14" width="{max_w}" height="12" rx="6" fill="{t["card_elev"]}"/>
          <rect x="0" y="14" width="0" height="12" rx="6" fill="{col}">
            <animate attributeName="width" values="0;{bw:.1f};{bw:.1f};0" keyTimes="0;0.24;0.88;1" dur="7.5s" begin="{idx*0.28:.2f}s" repeatCount="indefinite"/>
          </rect>
        </g>''')

    eq = []
    eq_colors = [t["accent"], t["cyan"], t["gold"], t["purple"], t["green"], t["accent2"]]
    for i in range(6):
        ex = 508 + i * 9
        col = eq_colors[i]
        eq.append(
            f'<rect x="{ex}" y="26" width="5" height="12" rx="2" fill="{col}">'
            f'<animate attributeName="height" values="4;16;6;14;4" dur="{1.1 + i*0.17:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="34;22;32;24;34" dur="{1.1 + i*0.17:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 585 258" width="585" height="258" role="img" aria-label="Top Public Languages Card">
  <defs>
    <linearGradient id="lg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["purple"]}"/>
      <stop offset="100%" stop-color="{t["gold"]}"/>
    </linearGradient>
    <style>
      .lbeam {{ stroke-dasharray: 140 1600; animation: lb 6.5s linear infinite reverse; }}
      @keyframes lb {{ from {{ stroke-dashoffset: 1740; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <rect width="585" height="258" rx="18" fill="{t["card"]}"/>
  <rect x="1" y="1" width="583" height="256" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect class="lbeam" x="1" y="1" width="583" height="256" rx="18" fill="none" stroke="url(#lg)" stroke-width="2.2"/>
  <text x="26" y="38" font-family="{FONT_MONO}" font-size="14" font-weight="800" fill="{t["cyan"]}" letter-spacing="1.6">&#x1F525; TOP LANGUAGES</text>
  {''.join(eq)}
  {''.join(bars)}
</svg>'''


# ---------------------------------------------------------
# 8. NEON TROPHY CASE (1200 x 192) — Calculated live from real stats
# ---------------------------------------------------------
def rank_for(val, thresholds):
    for rank, th in thresholds:
        if val >= th:
            return rank
    return "B"


def make_trophies(s: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    trophies = [
        ("CONTRIBS", rank_for(s["total_contribs"], [("SSS", 1500), ("S+", 1000), ("S", 800), ("A+", 500), ("A", 200)]), f"{s['total_contribs']} / yr", t["accent"], "&#x26A1;"),
        ("STREAK", rank_for(s["longest_streak"], [("S+", 60), ("S", 30), ("A+", 14), ("A", 7)]), f"{s['longest_streak']}d best", t["gold"], "&#x1F525;"),
        ("REPOS", rank_for(s["all_repos"], [("S+", 50), ("S", 30), ("A+", 20), ("A", 10)]), f"{s['all_repos']} built", t["cyan"], "&#x1F4E6;"),
        ("POLYGLOT", rank_for(len(s["languages"]), [("S", 6), ("A+", 4), ("A", 3)]), f"{len(s['languages'])}+ langs", t["purple"], "&#x1F9E0;"),
        ("VETERAN", rank_for(s["years_active"], [("S", 5), ("A+", 3), ("A", 2)]), f"Since {s['created_year']}", t["green"], "&#x1F3C6;"),
    ]
    cards = []
    cw = 216
    gap = 18
    ox = (1200 - (5 * cw + 4 * gap)) // 2  # 24
    for idx, (label, rank, detail, col, icon) in enumerate(trophies):
        x = ox + idx * (cw + gap)
        cards.append(f'''
        <g transform="translate({x},60)">
          <rect width="{cw}" height="110" rx="16" fill="{t["card_elev"]}" stroke="{col}" stroke-opacity="0.45" stroke-width="1.4"/>
          <rect x="0" y="0" width="{cw}" height="3.5" rx="2" fill="{col}"/>
          <circle cx="48" cy="56" r="28" fill="none" stroke="{col}" stroke-opacity="0.3" stroke-width="1.5" stroke-dasharray="6 5">
            <animateTransform attributeName="transform" type="rotate" from="0 48 56" to="360 48 56" dur="{10 + idx*2}s" repeatCount="indefinite"/>
          </circle>
          <circle cx="48" cy="56" r="20" fill="{col}" fill-opacity="0.16">
            <animate attributeName="opacity" values="0.65;1;0.65" dur="2.6s" begin="{idx*0.35:.2f}s" repeatCount="indefinite"/>
          </circle>
          <text x="48" y="63" text-anchor="middle" font-size="20">{icon}</text>
          <text x="90" y="38" font-family="{FONT_MONO}" font-size="11" font-weight="800" fill="{t["muted"]}" letter-spacing="1.2">{label}</text>
          <text x="90" y="69" font-family="{FONT_SANS}" font-size="28" font-weight="900" fill="{col}">{rank}</text>
          <text x="90" y="90" font-family="{FONT_MONO}" font-size="11.5" fill="{t["text"]}">{esc(detail)}</text>
        </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 192" width="1200" height="192" role="img" aria-label="Animated GitHub Trophy Case">
  <defs>
    <clipPath id="trClip"><rect width="1200" height="192" rx="18"/></clipPath>
    <linearGradient id="trSh" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#trClip)">
    <rect width="1200" height="192" fill="{t["card"]}"/>
    <text x="28" y="38" font-family="{FONT_MONO}" font-size="14" font-weight="800" fill="{t["gold"]}" letter-spacing="1.8">&#x1F3C5; ACHIEVEMENTS &amp; TROPHY CASE</text>
    <text x="1172" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="12" fill="{t["muted"]}">RANKED LIVE FROM @MOHAMED-YAHYA1</text>
    {''.join(cards)}
    <rect x="-240" y="0" width="200" height="192" fill="url(#trSh)" transform="skewX(-18)">
      <animate attributeName="x" values="-240;1450;1450" keyTimes="0;0.38;1" dur="8s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="1" y="1" width="1198" height="190" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
</svg>'''


# ---------------------------------------------------------
# 9. DAILY DEV QUOTE / TIP (1200 x 106)
# ---------------------------------------------------------
def make_quote(s: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    q_text, q_author = DAILY_QUOTES[s["day_of_year"] % len(DAILY_QUOTES)]
    # Keep font readable if quote is long
    fsize = 17.5 if len(q_text) < 76 else 15.0
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 106" width="1200" height="106" role="img" aria-label="Daily Developer Quote">
  <defs>
    <linearGradient id="qg" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t["cyan"]}"/>
      <stop offset="100%" stop-color="{t["accent"]}"/>
    </linearGradient>
    <style>
      .qblink {{ animation: qb 1.1s steps(2, start) infinite; }}
      @keyframes qb {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    </style>
  </defs>
  <rect width="1200" height="106" rx="18" fill="{t["card"]}"/>
  <rect x="1" y="1" width="1198" height="104" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect x="20" y="20" width="5" height="66" rx="2.5" fill="url(#qg)"/>
  <text x="44" y="40" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{t["cyan"]}" letter-spacing="1.8">&#x1F4A1; DAILY DEV QUOTE · DAY #{s["day_of_year"]}</text>
  <text x="44" y="70" font-family="{FONT_SANS}" font-size="{fsize}" font-weight="700" fill="{t["text"]}">&#x201C;{esc(q_text)}&#x201D;<tspan class="qblink" fill="{t["accent"]}"> _</tspan></text>
  <text x="1172" y="70" text-anchor="end" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["muted"]}">— {esc(q_author)}</text>
</svg>'''


# ---------------------------------------------------------
# 10. PROJECT CARDS (585 x 170)
# ---------------------------------------------------------
def make_project_card(p: dict, idx: int, theme_name: str) -> str:
    t = THEMES[theme_name]
    col = p["lang_color"]
    tx = 26
    tag_els = []
    for tag in p["tags"]:
        tw = len(tag) * 7.8 + 24
        tag_els.append(
            f'<rect x="{tx}" y="122" width="{tw:.0f}" height="24" rx="12" fill="{t["card_elev"]}" stroke="{col}" stroke-opacity="0.45" stroke-width="1"/>'
            f'<text x="{tx + tw/2:.1f}" y="138" text-anchor="middle" font-family="{FONT_MONO}" font-size="11" font-weight="700" fill="{t["muted"]}">{esc(tag)}</text>'
        )
        tx += tw + 8

    badge_top = f"LIVE DEMO · {esc(p['lang'])}" if p["demo"] else f"PUBLIC REPO · {esc(p['lang'])}"
    cta = "Open Live &#x2197;" if p["demo"] else "View &#x2192;"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 585 170" width="585" height="170" role="img" aria-label="{esc(p['name'])}">
  <defs>
    <clipPath id="pc{idx}"><rect width="585" height="170" rx="18"/></clipPath>
    <linearGradient id="pg{idx}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{col}"/>
      <stop offset="100%" stop-color="{t["accent"]}"/>
    </linearGradient>
    <linearGradient id="psh{idx}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <style>
      .pb{idx} {{ stroke-dasharray: 120 1420; animation: pbmove {5.5 + idx*0.7:.1f}s linear infinite; }}
      @keyframes pbmove {{ from {{ stroke-dashoffset: 1540; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <g clip-path="url(#pc{idx})">
    <rect width="585" height="170" fill="{t["card"]}"/>
    <rect x="0" y="0" width="585" height="4" fill="url(#pg{idx})"/>
    <circle cx="536" cy="40" r="18" fill="none" stroke="{col}" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="6 5">
      <animateTransform attributeName="transform" type="rotate" from="0 536 40" to="360 536 40" dur="{9 + idx*2}s" repeatCount="indefinite"/>
    </circle>
    <circle cx="536" cy="40" r="4.5" fill="{col}">
      <animate attributeName="opacity" values="1;0.35;1" dur="1.8s" begin="{idx*0.3:.1f}s" repeatCount="indefinite"/>
    </circle>
    <text x="26" y="46" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" fill="{col}" letter-spacing="1.2">{badge_top}</text>
    <text x="26" y="76" font-family="{FONT_SANS}" font-size="22" font-weight="900" fill="{t["text"]}">{esc(p["name"])}</text>
    <text x="26" y="102" font-family="{FONT_SANS}" font-size="14" fill="{t["muted"]}">{p["desc"]}</text>
    {''.join(tag_els)}
    <text x="559" y="138" text-anchor="end" font-family="{FONT_MONO}" font-size="12.5" font-weight="800" fill="{col}">{cta}</text>
    <rect x="-180" y="0" width="130" height="170" fill="url(#psh{idx})" transform="skewX(-18)">
      <animate attributeName="x" values="-180;760;760" keyTimes="0;0.35;1" dur="{6.5 + idx*0.9:.1f}s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="1" y="1" width="583" height="168" rx="18" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect class="pb{idx}" x="1" y="1" width="583" height="168" rx="18" fill="none" stroke="url(#pg{idx})" stroke-width="2.4"/>
</svg>'''


# ---------------------------------------------------------
# 11. ANIMATED SOCIAL BUTTONS (278 x 66)
# ---------------------------------------------------------
def make_social(label: str, sub: str, c1: str, c2: str, idx: int, theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 278 66" width="278" height="66" role="img" aria-label="{esc(label)}">
  <defs>
    <clipPath id="sc{idx}"><rect width="278" height="66" rx="15"/></clipPath>
    <linearGradient id="scg{idx}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{c1}"/>
      <stop offset="100%" stop-color="{c2}"/>
    </linearGradient>
    <style>
      .sbb{idx} {{ stroke-dasharray: 85 600; animation: sbm 4.5s linear infinite; }}
      @keyframes sbm {{ from {{ stroke-dashoffset: 685; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <g clip-path="url(#sc{idx})">
    <rect width="278" height="66" fill="{t["card"]}"/>
    <circle cx="34" cy="33" r="15" fill="url(#scg{idx})" opacity="0.2"/>
    <circle cx="34" cy="33" r="7" fill="url(#scg{idx})">
      <animate attributeName="r" values="6;8.5;6" dur="2.1s" begin="{idx*0.35:.2f}s" repeatCount="indefinite"/>
    </circle>
    <text x="62" y="29" font-family="{FONT_MONO}" font-size="13.5" font-weight="800" fill="{t["text"]}" letter-spacing="1.2">{esc(label)}</text>
    <text x="62" y="48" font-family="{FONT_MONO}" font-size="11.5" fill="{t["muted"]}">{esc(sub)}</text>
    <text x="256" y="38" text-anchor="end" font-family="{FONT_MONO}" font-size="15" font-weight="800" fill="{c1}">&#x2197;</text>
  </g>
  <rect x="1" y="1" width="276" height="64" rx="15" fill="none" stroke="{t["border"]}" stroke-width="1.3"/>
  <rect class="sbb{idx}" x="1" y="1" width="276" height="64" rx="15" fill="none" stroke="url(#scg{idx})" stroke-width="2.2"/>
</svg>'''


# ---------------------------------------------------------
# 11b. ANIMATED PORTFOLIO CTA BANNER (1200 x 88)
# ---------------------------------------------------------
def make_portfolio_cta(theme_name: str) -> str:
    t = THEMES[theme_name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 88" width="1200" height="88" role="img" aria-label="Visit Mohamed Mahmoud Portfolio — {PORTFOLIO_DOMAIN}">
  <defs>
    <clipPath id="pfClip"><rect width="1200" height="88" rx="16"/></clipPath>
    <linearGradient id="pfGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t["accent"]}">
        <animate attributeName="stop-color" values="{t["accent"]};{t["cyan"]};{t["purple"]};{t["accent"]}" dur="6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="50%" stop-color="{t["purple"]}">
        <animate attributeName="stop-color" values="{t["purple"]};{t["gold"]};{t["accent"]};{t["purple"]}" dur="6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="{t["cyan"]}">
        <animate attributeName="stop-color" values="{t["cyan"]};{t["accent"]};{t["gold"]};{t["cyan"]}" dur="6s" repeatCount="indefinite"/>
      </stop>
    </linearGradient>
    <linearGradient id="pfSh" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <style>
      .pfbeam {{ stroke-dasharray: 220 2400; animation: pfb 5.5s linear infinite; }}
      @keyframes pfb {{ from {{ stroke-dashoffset: 2620; }} to {{ stroke-dashoffset: 0; }} }}
    </style>
  </defs>
  <g clip-path="url(#pfClip)">
    <rect width="1200" height="88" fill="{t["card"]}"/>
    <circle cx="48" cy="44" r="22" fill="url(#pfGrad)" opacity="0.18"/>
    <circle cx="48" cy="44" r="10" fill="url(#pfGrad)">
      <animate attributeName="r" values="8.5;12;8.5" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="88" y="39" font-family="{FONT_MONO}" font-size="11.5" font-weight="800" fill="{t["cyan"]}" letter-spacing="1.8">&#x1F310; LIVE PORTFOLIO · EXPLORE MY WORK</text>
    <text x="88" y="64" font-family="{FONT_SANS}" font-size="22" font-weight="900" fill="{t["text"]}">{PORTFOLIO_DOMAIN}</text>
    <g transform="translate(960,24)">
      <rect width="212" height="40" rx="20" fill="url(#pfGrad)"/>
      <text x="106" y="25.5" text-anchor="middle" font-family="{FONT_MONO}" font-size="13.5" font-weight="800" fill="#0C0709" letter-spacing="1">VISIT SITE &#x2197;</text>
    </g>
    <rect x="-220" y="0" width="180" height="88" fill="url(#pfSh)" transform="skewX(-20)">
      <animate attributeName="x" values="-220;1420;1420" keyTimes="0;0.38;1" dur="5.5s" repeatCount="indefinite"/>
    </rect>
  </g>
  <rect x="1" y="1" width="1198" height="86" rx="16" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
  <rect class="pfbeam" x="1" y="1" width="1198" height="86" rx="16" fill="none" stroke="url(#pfGrad)" stroke-width="2.6"/>
</svg>'''


# ---------------------------------------------------------
# 12. ANIMATED WAVE FOOTER (1200 x 135)
# ---------------------------------------------------------
def make_footer(s: dict, theme_name: str) -> str:
    t = THEMES[theme_name]
    def top_wave(y_base, amp, phase=0):
        pts = ["M 0 0 L 2400 0"]
        for x in range(2400, -1, -100):
            y = y_base + amp * math.sin((x / 1200.0) * 2 * math.pi * 2 + phase)
            pts.append(f"L {x} {y:.1f}")
        pts.append("Z")
        return " ".join(pts)

    fw1 = top_wave(32, 12, 0.5)
    fw2 = top_wave(22, 10, 2.5)
    bars = []
    eq_colors = [t["accent"], t["cyan"], t["gold"], t["purple"], t["green"]]
    for i in range(18):
        bx = 44 + i * 14
        col = eq_colors[i % len(eq_colors)]
        bars.append(
            f'<rect x="{bx}" y="86" width="6" height="16" rx="3" fill="{col}" opacity="0.85">'
            f'<animate attributeName="height" values="6;26;10;22;6" dur="{1.2 + (i % 5)*0.23:.2f}s" begin="-{i*0.15:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="98;78;94;82;98" dur="{1.2 + (i % 5)*0.23:.2f}s" begin="-{i*0.15:.2f}s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 135" width="1200" height="135" role="img" aria-label="Animated Footer">
  <defs>
    <clipPath id="fClip"><rect width="1200" height="135" rx="20"/></clipPath>
    <style>
      .fw1 {{ animation: fwm 10s linear infinite; }}
      .fw2 {{ animation: fwm 14s linear infinite reverse; }}
      @keyframes fwm {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-1200px); }} }}
    </style>
  </defs>
  <g clip-path="url(#fClip)">
    <rect width="1200" height="135" fill="{t["card"]}"/>
    <path class="fw2" d="{fw2}" fill="{t["wave2"]}" fill-opacity="0.22"/>
    <path class="fw1" d="{fw1}" fill="{t["wave1"]}" fill-opacity="0.30"/>
    {''.join(bars)}
    <text x="600" y="84" text-anchor="middle" font-family="{FONT_MONO}" font-size="16" font-weight="800" fill="{t["text"]}" letter-spacing="1.2">git push origin main · Thanks for visiting! &#x1F680;</text>
    <text x="600" y="108" text-anchor="middle" font-family="{FONT_MONO}" font-size="12" fill="{t["muted"]}">Auto-updated daily · Egypt &#x1F1EA;&#x1F1EC; · {s["year"]}</text>
    <text x="1156" y="96" text-anchor="end" font-family="{FONT_MONO}" font-size="12.5" font-weight="700" fill="{t["green"]}">&#x25CF; Always building</text>
  </g>
  <rect x="1" y="1" width="1198" height="133" rx="20" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>
</svg>'''


def pic(name: str, alt: str, width: str = "100%") -> str:
    return (
        f'<picture>'
        f'<source media="(prefers-color-scheme: dark)" srcset="profile/animated/{name}-dark.svg">'
        f'<img src="profile/animated/{name}-light.svg" alt="{alt}" width="{width}">'
        f'</picture>'
    )


def build_readme(s: dict) -> str:
    p_links = []
    for p in PROJECTS:
        href = p["demo"] if p["demo"] else p["url"]
        p_links.append(f'<a href="{href}">{pic(p["file"], p["name"], "49%")}</a>')

    return f"""<p align="center">
  {pic("hero", "Mohamed Mahmoud — Full-Stack Developer, CS Student & AI Enthusiast from Egypt")}
</p>

<p align="center">
  <a href="{PORTFOLIO_URL}"><img src="https://img.shields.io/badge/Portfolio-{PORTFOLIO_DOMAIN.replace('-', '--')}-00E5FF?style=for-the-badge&logo=vercel&logoColor=white" alt="Portfolio" /></a>
  <img src="https://komarev.com/ghpvc/?username={USERNAME}&label=Profile%20Views&color=FF2E4D&style=for-the-badge" alt="Profile Views" />
  <a href="https://github.com/{USERNAME}?tab=followers"><img src="https://img.shields.io/github/followers/{USERNAME}?label=Followers&color=00E5FF&style=for-the-badge&logo=github" alt="Followers" /></a>
  <a href="https://github.com/{USERNAME}?tab=repositories"><img src="https://img.shields.io/badge/Public%20Repos-{s['public_repos']}-A855F7?style=for-the-badge&logo=github" alt="Public Repos" /></a>
  <img src="https://img.shields.io/badge/Contributions-{s['total_contribs']}%2Fyr-FFB800?style=for-the-badge&logo=git" alt="Contributions" />
</p>

<p align="center">
  {pic("divider", "Animated neon divider")}
</p>

<p align="center">
  {pic("terminal", "About me — Live animated terminal")}
</p>

<p align="center">
  {pic("stack", "Animated tech stack marquee")}
</p>

<p align="center">
  {pic("roadmap", "Currently Building and Learning Roadmap")}
</p>

<p align="center">
  {pic("divider", "Animated neon divider")}
</p>

<p align="center">
  {pic("stats", f"GitHub stats: {s['total_contribs']} contributions, {s['all_repos']} repos, {s['longest_streak']}d longest streak", "49%")}
  {pic("languages", "Top public languages breakdown", "49%")}
</p>

<p align="center">
  {pic("trophies", "Animated GitHub Trophy Case")}
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/output/github-contribution-grid-snake-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/output/github-contribution-grid-snake.svg" />
    <img alt="GitHub Contribution Snake" src="https://raw.githubusercontent.com/{USERNAME}/{USERNAME}/output/github-contribution-grid-snake.svg" width="100%" />
  </picture>
</p>

<p align="center">
  {pic("divider", "Animated neon divider")}
</p>

<h2 align="center">Featured Projects</h2>

<p align="center">
  {p_links[0]}
  {p_links[1]}
</p>

<p align="center">
  {p_links[2]}
  {p_links[3]}
</p>

<p align="center">
  {pic("quote", "Daily Developer Quote")}
</p>

<p align="center">
  {pic("divider", "Animated neon divider")}
</p>

<h2 align="center">Connect With Me</h2>

<p align="center">
  <a href="{PORTFOLIO_URL}">{pic("portfolio", f"Visit Portfolio — {PORTFOLIO_DOMAIN}", "100%")}</a>
</p>

<p align="center">
  <a href="https://instagram.com/m.mahmoud4671">{pic("social-instagram", "Instagram", "23%")}</a>
  <a href="https://github.com/mohamed-yahya1">{pic("social-github", "GitHub", "23%")}</a>
  <a href="https://www.linkedin.com/in/mohamed-mahmoud-807ab2266">{pic("social-linkedin", "LinkedIn", "23%")}</a>
  <a href="mailto:mohamed.m.yahya12@gmail.com">{pic("social-email", "Email", "23%")}</a>
</p>

<p align="center">
  {pic("footer", "Animated wave footer — Thanks for visiting!")}
</p>
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=".")
    parser.add_argument("--stats-file", default="")
    args = parser.parse_args()

    out_dir = os.path.abspath(args.out_dir)
    anim_dir = os.path.join(out_dir, "profile", "animated")
    os.makedirs(anim_dir, exist_ok=True)
    cache_path = os.path.join(out_dir, "profile", "stats-cache.json")

    if args.stats_file:
        raw_stats = load_json_any_encoding(args.stats_file)
        s = compute_stats(raw_stats)
    else:
        token = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
        if not token:
            raise SystemExit("ERROR: Set GITHUB_TOKEN / PROFILE_TOKEN or pass --stats-file")
        raw_stats = fetch_graphql(token)
        s = compute_stats(raw_stats)
        # Preserve higher totals when running with default repo-scoped GITHUB_TOKEN (cannot list private repos)
        if not os.environ.get("PROFILE_TOKEN") and os.path.exists(cache_path):
            cached = load_json_any_encoding(cache_path)
            if s["all_repos"] <= s["public_repos"] and cached.get("all_repos", 0) > s["all_repos"]:
                s["all_repos"] = int(cached["all_repos"])
            if s["restricted_contribs"] == 0 and cached.get("total_contribs", 0) > s["total_contribs"]:
                s["total_contribs"] = int(cached["total_contribs"])
                s["longest_streak"] = max(s["longest_streak"], int(cached.get("longest_streak", 0)))

    # Save lightweight aggregate cache (no private repo names!)
    cache_obj = {
        "total_contribs": s["total_contribs"],
        "all_repos": s["all_repos"],
        "public_repos": s["public_repos"],
        "longest_streak": s["longest_streak"],
        "current_streak": s["current_streak"],
        "updated": s["date_str"],
    }
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(cache_obj, f, indent=2)
        f.write("\n")

    files = {}
    for th in ("dark", "light"):
        files[f"profile/animated/hero-{th}.svg"] = make_hero(s, th)
        files[f"profile/animated/divider-{th}.svg"] = make_divider(th)
        files[f"profile/animated/terminal-{th}.svg"] = make_terminal(s, th)
        files[f"profile/animated/stack-{th}.svg"] = make_stack(th)
        files[f"profile/animated/roadmap-{th}.svg"] = make_roadmap(th)
        files[f"profile/animated/stats-{th}.svg"] = make_stats(s, th)
        files[f"profile/animated/languages-{th}.svg"] = make_languages(s, th)
        files[f"profile/animated/trophies-{th}.svg"] = make_trophies(s, th)
        files[f"profile/animated/quote-{th}.svg"] = make_quote(s, th)
        files[f"profile/animated/portfolio-{th}.svg"] = make_portfolio_cta(th)
        files[f"profile/animated/footer-{th}.svg"] = make_footer(s, th)
        for i, p in enumerate(PROJECTS):
            files[f"profile/animated/{p['file']}-{th}.svg"] = make_project_card(p, i, th)
        for i, (fname, lbl, sub, c1, c2) in enumerate(SOCIALS):
            files[f"profile/animated/{fname}-{th}.svg"] = make_social(lbl, sub, c1, c2, i, th)

    for rel, content in files.items():
        ET.fromstring(content.encode("utf-8"))
        full = os.path.join(out_dir, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)

    readme = build_readme(s)
    with open(os.path.join(out_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    print(
        f"OK: {len(files)} SVGs + README.md + stats-cache.json | "
        f"contribs={s['total_contribs']}, all_repos={s['all_repos']}, public={s['public_repos']}, "
        f"streak={s['current_streak']}/{s['longest_streak']}d, day=#{s['day_of_year']}"
    )


if __name__ == "__main__":
    main()
