#!/usr/bin/env python3
"""Fetch blog statistics from the GoatCounter API and write them as one JSON file.

Usage: GOATCOUNTER_TOKEN=... python3 scripts/goatcounter_stats.py OUT.json

The token needs only the "Read statistics" permission. The output holds
aggregated visitor counts only: no token and no per-visitor data.
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

SITE = os.environ.get("GOATCOUNTER_SITE", "bzantium")
API = f"https://{SITE}.goatcounter.com/api/v0"
# GoatCounter was added to the blog on this day; there is no data before it.
SINCE = dt.datetime(2026, 12, 1, tzinfo=dt.timezone.utc)
RANGES = {"today": 0, "7d": 7, "30d": 30, "all": None}
LISTS = ["toprefs", "locations", "browsers", "systems", "sizes"]
POSTS_PREFIX = "/posts/"


def get(path, **params):
    query = urllib.parse.urlencode(params, doseq=True)
    req = urllib.request.Request(
        f"{API}{path}?{query}",
        headers={"Authorization": f"Bearer {os.environ['GOATCOUNTER_TOKEN']}", "Content-Type": "application/json"},
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                time.sleep(0.3)  # the API allows 4 requests per second
                return json.load(resp)
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 4:
                time.sleep(2 ** attempt)
                continue
            if e.code == 404:
                return {}  # the API answers 404 while a site has no visits yet
            body = e.read().decode("utf-8", "replace")[:500]
            raise SystemExit(f"GET {path} failed: HTTP {e.code}: {body}") from None


def iso(t):
    return t.strftime("%Y-%m-%dT%H:00:00Z")


def rows(data, key="stats"):
    return [{"id": r.get("id", ""), "name": r.get("name") or "", "count": r.get("count", 0)} for r in data.get(key) or []]


def main(out):
    now = dt.datetime.now(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    end = iso(now + dt.timedelta(hours=1))  # include the current, unfinished hour
    span = {"start": iso(SINCE), "end": end}

    total = get("/stats/total", **span)

    # Every path with its visitors per day, so the page can sum any date range.
    pages, params = [], dict(span, limit=100, daily="true")
    while True:
        data = get("/stats/hits", **params)
        batch = data.get("hits") or []
        for h in batch:
            if h.get("event"):
                continue
            days = {s["day"]: s["daily"] for s in h.get("stats") or [] if s.get("daily")}
            pages.append({"path": h["path"], "path_id": h["path_id"], "title": h.get("title") or "", "days": days})
        if not data.get("more") or not batch:
            break
        params["exclude_paths"] = params.get("exclude_paths", []) + [h["path_id"] for h in batch]

    # Referrers, countries, browsers, systems and screen sizes cannot be split by
    # day through the API, so fetch them once per range.
    ranges = {}
    for key, days in RANGES.items():
        if days is None:
            start = SINCE
        elif days == 0:
            start = now.replace(hour=0)
        else:
            start = max(SINCE, now - dt.timedelta(days=days))
        r = {"start": iso(start), "end": end}
        ranges[key] = {name: rows(get(f"/stats/{name}", limit=25, **r)) for name in LISTS}
        # Sources and countries for each post, for the per-post view.
        ranges[key]["posts"] = {
            p["path"]: {
                "toprefs": rows(get(f"/stats/hits/{p['path_id']}", limit=10, **r), key="refs"),
                "locations": rows(get("/stats/locations", limit=10, include_paths=[p["path_id"]], **r)),
            }
            for p in pages
            if p["path"].startswith(POSTS_PREFIX)
        }

    stats = {
        "site": SITE,
        "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "since": SINCE.strftime("%Y-%m-%d"),
        # Hourly counts make the "Today" chart and the weekday x hour heatmap.
        "daily": [{"day": s["day"], "count": s.get("daily", 0), "hourly": s.get("hourly") or []} for s in total.get("stats") or []],
        "pages": pages,
        "ranges": ranges,
    }
    with open(out, "w") as f:
        json.dump(stats, f, separators=(",", ":"), ensure_ascii=False)
    print(f"Wrote {out}: {total.get('total', 0)} visitors, {len(pages)} paths")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "stats.json")
