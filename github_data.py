"""Public repo stats from the GitHub API (no token), with a cached fallback."""

import http.client
import json
import os
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone


def fetch_repos(user: str, timeout: float = 10.0) -> list[dict]:
    url = f"https://api.github.com/users/{user}/repos?per_page=100&type=owner"
    req = urllib.request.Request(url, headers={"User-Agent": "profile-generator",
                                               "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    if not isinstance(data, list):
        raise ValueError("unexpected GitHub API response")
    return data


def summarize(repos: list[dict]) -> dict:
    own = [r for r in repos if not r.get("fork") and not r.get("archived")]
    langs = Counter(r["language"] for r in own if r.get("language"))
    total = sum(langs.values())
    top = [[name, round(100 * n / total)] for name, n in
           sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))[:4]] if total else []
    return {"public_repos": len(own), "languages": top}


def load_stats(user: str, cache_path: str, fetch=fetch_repos, offline: bool = False) -> tuple[dict, bool]:
    if not offline:
        try:
            stats = summarize(fetch(user, timeout=10.0))
        except (OSError, ValueError, urllib.error.URLError, http.client.HTTPException) as err:
            print(f"GitHub API unavailable ({err.__class__.__name__}: {err})")
        else:
            record = dict(stats, fetched_at=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
            with open(cache_path, "w", encoding="utf-8") as f:
                json.dump(record, f, indent=2)
                f.write("\n")
            return stats, False
    if not os.path.exists(cache_path):
        raise FileNotFoundError(f"no GitHub data: the API was not used or failed, and there is no cache at {cache_path}")
    with open(cache_path, encoding="utf-8") as f:
        cached = json.load(f)
    print(f"using cached GitHub data from {cached.get('fetched_at', 'an unknown time')}")
    return {"public_repos": cached["public_repos"], "languages": cached["languages"]}, True
