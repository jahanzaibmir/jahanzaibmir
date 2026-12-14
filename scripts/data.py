"""Live data for the profile: GitHub GraphQL + the Wireshark GitLab API.

Needs GITHUB_TOKEN (the Actions token is enough; locally: `gh auth token`).
"""

import datetime as dt
import json
import os
import urllib.parse
import urllib.request

LOGIN = "jahanzaibmir"
GITLAB_USER = "jahanzaibmir"
GITLAB_PROJECT = "wireshark/wireshark"
GITLAB_EMAIL = "jahanzaibashraf1318@gmail.com"

USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name description url stargazerCount forkCount pushedAt
        primaryLanguage { name color }
        languages(first: 12, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""

YEAR_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def _get(url, headers=None, body=None):
    req = urllib.request.Request(url, data=body, headers={"User-Agent": "jahanzaibmir-profile", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def graphql(query, **variables):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set (locally: export GITHUB_TOKEN=$(gh auth token))")
    out = _get("https://api.github.com/graphql",
               {"Authorization": f"bearer {token}", "Content-Type": "application/json"},
               json.dumps({"query": query, "variables": variables}).encode())
    if out.get("errors"):
        raise SystemExit(f"GraphQL error: {out['errors']}")
    return out["data"]


def streaks(days):
    """Current and longest run of days with at least one contribution."""
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)
    current = 0
    tail = list(days)
    if tail and tail[-1]["count"] == 0:
        tail = tail[:-1]          # today isn't over yet
    for d in reversed(tail):
        if not d["count"]:
            break
        current += 1
    return current, longest


def github():
    u = graphql(USER_QUERY, login=LOGIN)["user"]
    now = dt.datetime.now(dt.timezone.utc)
    created = dt.datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00"))

    # Lifetime calendar, one year per query (the API caps a window at a year).
    all_days, totals = {}, {"commits": 0, "prs": 0, "issues": 0, "reviews": 0, "private": 0, "total": 0}
    start = created
    while start < now:
        end = min(start + dt.timedelta(days=365), now)
        c = graphql(YEAR_QUERY, login=LOGIN, **{"from": start.isoformat(), "to": end.isoformat()})["user"]["contributionsCollection"]
        totals["commits"] += c["totalCommitContributions"]
        totals["prs"] += c["totalPullRequestContributions"]
        totals["issues"] += c["totalIssueContributions"]
        totals["reviews"] += c["totalPullRequestReviewContributions"]
        totals["private"] += c["restrictedContributionsCount"]
        totals["total"] += c["contributionCalendar"]["totalContributions"]
        for w in c["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                all_days[d["date"]] = d["contributionCount"]
        start = end

    # Last-year calendar (default window) for the 3D chart.
    cal = graphql(YEAR_QUERY, login=LOGIN, **{
        "from": (now - dt.timedelta(days=364)).replace(hour=0, minute=0, second=0, microsecond=0).isoformat(),
        "to": now.isoformat()})["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[{"date": d["date"], "count": d["contributionCount"]} for d in w["contributionDays"]] for w in cal["weeks"]]

    days = [{"date": k, "count": v} for k, v in sorted(all_days.items())]
    current, longest = streaks(days)

    repos = u["repositories"]["nodes"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, {"size": 0, "color": e["node"]["color"]})
            langs[n]["size"] += e["size"]

    return {
        "now": now.date().isoformat(),
        "year_total": cal["totalContributions"],
        "weeks": weeks,
        "lifetime": totals,
        "streak": {"current": current, "longest": longest},
        "stars": sum(r["stargazerCount"] for r in repos),
        "forks": sum(r["forkCount"] for r in repos),
        "repos": {r["name"]: r for r in repos},
        "repo_count": u["repositories"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "pull_requests": u["pullRequests"]["totalCount"],
        "languages": sorted(({"name": k, **v} for k, v in langs.items()), key=lambda l: -l["size"]),
    }


def wireshark():
    pid = urllib.parse.quote(GITLAB_PROJECT, safe="")
    base = f"https://gitlab.com/api/v4/projects/{pid}"
    q = urllib.parse.urlencode({"author_username": GITLAB_USER, "state": "merged", "per_page": 100})
    mrs = sorted(_get(f"{base}/merge_requests?{q}"), key=lambda m: m["merged_at"], reverse=True)
    commits, page = 0, 1
    while True:
        q = urllib.parse.urlencode({"author": GITLAB_EMAIL, "ref_name": "master", "per_page": 100, "page": page})
        batch = _get(f"{base}/repository/commits?{q}")
        commits += len(batch)
        if len(batch) < 100:
            break
        page += 1
    return {
        "commits": commits,
        "mrs": [{"iid": m["iid"], "title": m["title"], "merged": m["merged_at"][:10], "url": m["web_url"]} for m in mrs],
    }


def fetch():
    return {"github": github(), "wireshark": wireshark()}


if __name__ == "__main__":
    d = fetch()
    g = d["github"]
    print(json.dumps({k: v for k, v in g.items() if k not in ("weeks", "repos")}, indent=1)[:1500])
    print("featured:", list(g["repos"])[:8])
    print("wireshark:", d["wireshark"]["commits"], d["wireshark"]["mrs"][:2])
