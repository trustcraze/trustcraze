#!/usr/bin/env python3
"""Fetch real GitHub stats via GraphQL into profile/data/github.json.

Uses the GITHUB_TOKEN that GitHub Actions provides for free. With no token
(local preview) it prints a message and exits 0, so render.py falls back
to clearly-labelled sample data.
"""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILE = os.path.join(ROOT, "profile")

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        isFork
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def streaks(days):
    """days: list of (date, count) sorted ascending."""
    longest = run = 0
    for _, count in days:
        run = run + 1 if count > 0 else 0
        longest = max(longest, run)
    by_date = dict(days)
    today = date.today()
    cursor = today if by_date.get(today, 0) > 0 else today - timedelta(days=1)
    current = 0
    while by_date.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    return current, longest


def main():
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if not token:
        print("no GITHUB_TOKEN set — keeping sample data")
        return 0
    with open(os.path.join(PROFILE, "config.json"), encoding="utf-8") as fh:
        username = json.load(fh)["username"]
    payload = json.dumps({"query": QUERY, "variables": {"login": username}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-cards",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        result = json.load(resp)
    if result.get("errors"):
        print("GraphQL errors:", result["errors"], file=sys.stderr)
        return 1
    user = result["data"]["user"]
    contrib = user["contributionsCollection"]
    calendar = contrib["contributionCalendar"]
    days = []
    weeks = []
    for week in calendar["weeks"]:
        counts = []
        for day in week["contributionDays"]:
            counts.append(day["contributionCount"])
            days.append((date.fromisoformat(day["date"]), day["contributionCount"]))
        weeks.append(counts)
    current, longest = streaks(sorted(days))

    lang_sizes = {}
    stars = 0
    for repo in user["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        if repo["isFork"]:
            continue  # only count languages from my own repos
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            entry = lang_sizes.setdefault(
                name, {"name": name, "size": 0, "color": edge["node"]["color"] or "#39D353"})
            entry["size"] += edge["size"]
    total_size = sum(e["size"] for e in lang_sizes.values()) or 1
    languages = [
        {"name": e["name"], "percent": round(e["size"] * 100 / total_size, 1), "color": e["color"]}
        for e in sorted(lang_sizes.values(), key=lambda e: -e["size"])[:5]
    ]
    if not languages:
        languages = [{"name": "Python", "percent": 100, "color": "#3572A5"}]

    data = {
        "sample": False,
        "stats": {
            "commits": contrib["totalCommitContributions"],
            "prs": contrib["totalPullRequestContributions"],
            "issues": contrib["totalIssueContributions"],
            "stars": stars,
            "repos": user["repositories"]["totalCount"],
        },
        "languages": languages,
        "calendar": weeks,
        "total_contributions": calendar["totalContributions"],
        "current_streak": current,
        "longest_streak": longest,
    }
    out_dir = os.path.join(PROFILE, "data")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "github.json"), "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    print(f"fetched real stats for {username}: {data['stats']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
