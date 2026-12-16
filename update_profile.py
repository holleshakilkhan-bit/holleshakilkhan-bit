#!/usr/bin/env python3
"""Update the profile README with the latest public repositories."""
import json
import re
import urllib.request
from datetime import datetime, timezone

USERNAME = "holleshakilkhan-bit"
START = "<!-- LATEST-PROJECTS:START -->"
END = "<!-- LATEST-PROJECTS:END -->"


def fetch_repos():
    url = (
        f"https://api.github.com/users/{USERNAME}/repos"
        "?sort=pushed&direction=desc&per_page=100&type=owner"
    )
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "profile-auto-update"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def main():
    repos = [r for r in fetch_repos()
             if not r.get("fork") and r["name"] != USERNAME][:5]
    lines = []
    for r in repos:
        desc = (r.get("description") or "Project").strip()
        stars = r.get("stargazers_count", 0)
        lang = r.get("language") or ""
        meta = " · ".join(x for x in [lang, f"⭐ {stars}" if stars else ""] if x)
        suffix = f" ({meta})" if meta else ""
        lines.append(f"- 🚀 [{r['name']}]({r['html_url']}) — {desc}{suffix}")
    today = datetime.now(timezone.utc).strftime("%d %B %Y")
    section = "\n".join(lines) + f"\n\n<sub>Last updated automatically: {today}</sub>"

    with open("README.md", encoding="utf-8") as f:
        readme = f.read()
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(readme):
        raise SystemExit("Markers not found in README.md")
    new = pattern.sub(f"{START}\n{section}\n{END}", readme)
    if new != readme:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(new)
        print("README updated")
    else:
        print("No change")


if __name__ == "__main__":
    main()
