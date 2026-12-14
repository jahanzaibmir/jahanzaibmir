"""Live data for the cards: public repos (GitHub GraphQL) and Wireshark MRs (GitLab API).

Needs GITHUB_TOKEN (the Actions token is enough; locally: `gh auth token`).
"""

import json
import os
import urllib.parse
import urllib.request

LOGIN = "jahanzaibmir"
GITLAB_USER = "jahanzaibmir"
GITLAB_PROJECT = "wireshark/wireshark"
GITLAB_EMAIL = "jahanzaibashraf1318@gmail.com"

REPOS_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      nodes { name description url stargazerCount forkCount pushedAt primaryLanguage { name } }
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


def github():
    repos = graphql(REPOS_QUERY, login=LOGIN)["user"]["repositories"]["nodes"]
    return {"repos": {r["name"]: r for r in repos}}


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
    print("repos:", sorted(d["github"]["repos"]))
    print("wireshark:", d["wireshark"]["commits"], "commits,", len(d["wireshark"]["mrs"]), "MRs")
