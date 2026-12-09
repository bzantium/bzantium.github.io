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
from zoneinfo import ZoneInfo

SITE = os.environ.get("GOATCOUNTER_SITE", "bzantium")
API = f"https://{SITE}.goatcounter.com/api/v0"
# Days and hours are counted in this time zone. Set the GoatCounter account to the
# same zone (Settings > Time zone) so its per-day and per-hour numbers line up.
TZ_NAME = os.environ.get("STATS_TZ", "Asia/Seoul")
TZ = ZoneInfo(TZ_NAME)
# GoatCounter was added to the blog on this day; there is no data before it.
SINCE = dt.datetime(2026, 12, 1, tzinfo=TZ)
RANGES = {"today": 0, "7d": 7, "30d": 30, "all": None}
LISTS = ["toprefs", "locations", "browsers", "systems", "sizes"]
POSTS_PREFIX = "/posts/"
# Demos (static apps under /demos/, listed on the /demos/ page) get a per-page view
# like posts. The stats page reads the same file for their titles.
DEMOS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_data", "demos.json")


def demo_paths():
    try:
        with open(DEMOS_FILE, encoding="utf-8") as f:
            return {p["path"].rstrip("/") for p in json.load(f)}
    except (OSError, ValueError, KeyError, TypeError):
        return set()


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
    return t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:00:00Z")


def rows(data, key="stats"):
    return [{"id": r.get("id", ""), "name": r.get("name") or "", "count": r.get("count", 0)} for r in data.get(key) or []]


def main(out):
    if not os.environ.get("GOATCOUNTER_TOKEN"):
        # Pull requests from forks get no secrets; skip instead of failing.
        print("GOATCOUNTER_TOKEN is not set; skipping.")
        return
    now = dt.datetime.now(TZ).replace(minute=0, second=0, microsecond=0)
    today = now.replace(hour=0)
    end = now + dt.timedelta(hours=1)  # include the current, unfinished hour
    span = {"start": iso(SINCE), "end": iso(end)}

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
    demos = demo_paths()
    for key, days in RANGES.items():
        # The same windows as the page: today so far, N days ending today for 7
        # and 30 days, and everything for all time.
        if days is None:
            start, stop = SINCE, end
        elif days == 0:
            start, stop = today, end
        else:
            start, stop = max(SINCE, today - dt.timedelta(days=days - 1)), end
        r = {"start": iso(start), "end": iso(stop)}
        ranges[key] = {name: rows(get(f"/stats/{name}", limit=25, **r)) for name in LISTS}
        # Sources and countries for each post, for the per-post view.
        ranges[key]["posts"] = {
            p["path"]: {
                "toprefs": rows(get(f"/stats/hits/{p['path_id']}", limit=10, **r), key="refs"),
                "locations": rows(get("/stats/locations", limit=10, include_paths=[p["path_id"]], **r)),
            }
            for p in pages
            if p["path"].startswith(POSTS_PREFIX) or p["path"].rstrip("/") in demos
        }

    stats = {
        "site": SITE,
        "generated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "timezone": TZ_NAME,
        "today": today.strftime("%Y-%m-%d"),
        "hour": now.hour,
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
