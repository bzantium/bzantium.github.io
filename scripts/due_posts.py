"""Print the posts whose date has passed since the last GitHub Pages build.

GitHub Pages builds with `future: false`, so a post dated later than the build is left out,
and nothing rebuilds the site when its date arrives. The Publish workflow runs this every
hour with the time of the latest Pages build; any output means a build is due.

Usage: python scripts/due_posts.py <last build time, ISO 8601> [now, ISO 8601]
"""

import pathlib
import re
import sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

DATE = re.compile(r"^date:\s*(.+?)\s*$", re.M)


def parse(text: str) -> datetime:
    text = text.strip().strip("'\"").replace("Z", "+00:00")
    for fmt in ("%Y-%m-%d %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%d %H:%M %z"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            pass
    return datetime.fromisoformat(text)


def due(posts_dir: pathlib.Path, last_build: datetime, now: datetime) -> list[str]:
    out = []
    for path in sorted(posts_dir.glob("*.md")):
        head = path.read_text(encoding="utf-8").split("\n---", 1)[0]
        m = DATE.search(head)
        if not m:
            continue
        when = parse(m.group(1))
        if when.tzinfo is None:  # _config.yml sets timezone: Asia/Seoul
            when = when.replace(tzinfo=ZoneInfo("Asia/Seoul"))
        if last_build < when <= now:
            out.append(f"{path.name} {when.isoformat()}")
    return out


if __name__ == "__main__":
    last = parse(sys.argv[1])
    now = parse(sys.argv[2]) if len(sys.argv) > 2 else datetime.now(timezone.utc)
    root = pathlib.Path(__file__).resolve().parent.parent
    for line in due(root / "_posts", last, now):
        print(line)
