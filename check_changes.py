#!/usr/bin/env python3
"""Check public web pages for text changes since the last run.

First run saves a snapshot. Later runs compare the page text with
the saved copy and print the lines that changed.
"""

import argparse
import difflib
import hashlib
import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def page_text(html):
    # drop tags and keep the visible words, one chunk per line
    text = re.sub(r"<[^>]+>", "\n", html)
    lines = []
    for line in text.splitlines():
        line = " ".join(line.split())
        if line:
            lines.append(line)
    return lines


def load_state(path):
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def main():
    parser = argparse.ArgumentParser(description="Watch public pages for text changes")
    parser.add_argument("--url", action="append", required=True, help="page to watch, repeat for more")
    parser.add_argument("--state", default="state.json", help="where snapshots are kept")
    parser.add_argument("--show-diff", action="store_true", help="print changed lines")
    args = parser.parse_args()

    state_path = Path(args.state)
    state = load_state(state_path)
    changed = 0

    for url in args.url:
        try:
            lines = page_text(fetch(url))
        except Exception as err:
            print(f"could not fetch {url}: {err}")
            continue

        digest = hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()
        old = state.get(url)

        if old is None:
            print(f"first check, snapshot saved: {url} ({len(lines)} lines)")
        elif old["hash"] == digest:
            print(f"no change: {url}")
        else:
            changed += 1
            print(f"changed: {url}")
            if args.show_diff:
                diff = difflib.unified_diff(old["lines"], lines, lineterm="")
                for row in list(diff)[:60]:
                    print(row)

        state[url] = {
            "hash": digest,
            "lines": lines,
            "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }

    state_path.write_text(json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
