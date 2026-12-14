"""Live data for the project cards: public repos from the GitHub GraphQL API.

Needs GITHUB_TOKEN (the Actions token is enough; locally: `gh auth token`).
"""

import json
import os
import urllib.request

LOGIN = "jahanzaibmir"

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


def fetch():
    return {"github": github()}


if __name__ == "__main__":
    d = fetch()
    print("repos:", sorted(d["github"]["repos"]))
