#!/usr/bin/env python3
import os, json, urllib.parse, urllib.request
from datetime import datetime, timezone
from urllib.error import HTTPError

QUERY = 'is:issue is:open label:"help wanted" archived:false sort:updated-desc'
PER_PAGE = 15

def looks_like_placeholder(token: str) -> bool:
    t = (token or "").strip()
    if not t:
        return True
    # common placeholders
    if "XXXXX" in t or "YOUR_TOKEN" in t or "PASTE" in t:
        return True
    # If it's not a typical GitHub token prefix, treat as placeholder-ish
    if not (t.startswith("ghp_") or t.startswith("github_pat_")):
        return True
    return False

def gh_request(url: str):
    token = os.environ.get("GITHUB_TOKEN", "").strip()

    def do_request(use_auth: bool):
        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "BTW-Huginn",
        }
        if use_auth:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)

    # 1) If token looks bogus, don't even try it.
    if looks_like_placeholder(token):
        return do_request(use_auth=False)

    # 2) Try authed first; if 401, fallback to public/unauth.
    try:
        return do_request(use_auth=True)
    except HTTPError as e:
        if e.code == 401:
            # token bad/expired/permissions/etc — fallback
            return do_request(use_auth=False)
        raise

def main():
    q = urllib.parse.quote(QUERY)
    url = f"https://api.github.com/search/issues?q={q}&per_page={PER_PAGE}"
    data = gh_request(url)

    items = []
    for it in data.get("items", []):
        items.append({
            "title": it.get("title",""),
            "url": it.get("html_url",""),
            "repo": (it.get("repository_url","").split("/repos/")[-1] if it.get("repository_url") else ""),
            "updated_at": it.get("updated_at",""),
            "comments": it.get("comments",0),
        })

    out_dir = os.path.join(os.path.expanduser("~"), "BTW", "Huginn_public", "out")
    os.makedirs(out_dir, exist_ok=True)

    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    base = "GitHub__help_wanted"
    out_json = os.path.join(out_dir, f"{base}.json")
    out_md = os.path.join(out_dir, f"{base}.md")

    payload = {
        "generated_at": stamp,
        "source": "GitHub Search API (falls back to unauth if token invalid/missing)",
        "query": QUERY,
        "count": len(items),
        "items": items,
    }

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    with open(out_md, "w", encoding="utf-8") as f:
        f.write(f"# Huginn — GitHub (Help Wanted)\n\n")
        f.write(f"- Generated: {stamp}\n")
        f.write(f"- Query: `{QUERY}`\n")
        f.write(f"- Count: {len(items)}\n\n")
        if not items:
            f.write("_No results._\n")
        else:
            for i, it in enumerate(items, 1):
                f.write(f"{i}. **{it['title']}**\n")
                if it["repo"]:
                    f.write(f"   - Repo: `{it['repo']}`\n")
                f.write(f"   - Updated: {it['updated_at']}\n")
                f.write(f"   - Comments: {it['comments']}\n")
                f.write(f"   - Link: {it['url']}\n\n")

    print(f"Huginn: GitHub — Help Wanted ({len(items)} results)\n")
    if not items:
        print("No results.")
    else:
        for i, it in enumerate(items, 1):
            print(f"{i:02d}. {it['title']}")
            if it["repo"]:
                print(f"    repo: {it['repo']}")
            print(f"    {it['url']}\n")

if __name__ == "__main__":
    main()
