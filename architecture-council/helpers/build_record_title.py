#!/usr/bin/env python3
"""build_record_title.py: the canonical Decision Record title and file name.

    python3 build_record_title.py <artefact-id> <single-item|cross-item> <mode>
    -> line 1: title       "ADR-012 | 2026-12-07 | tactical | single-item"
    -> line 2: file name   "2026-12-07-adr-012-tactical.md" (in .architecture-council/records/)

Cross-item runs pass the comma-joined sorted ids. The date is today (UTC) so titles
are the same on every machine. If the file name exists already, a -2, -3 ... suffix
is added by checking the records folder in the current directory.
"""
from __future__ import annotations

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

SCOPES = {"single-item", "cross-item"}
MODES = {"tactical", "strategic", "operational"}


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[2] not in SCOPES or sys.argv[3] not in MODES or not sys.argv[1].strip():
        sys.stderr.write(f"Usage: {sys.argv[0]} <artefact-id> <{'|'.join(sorted(SCOPES))}> <{'|'.join(sorted(MODES))}>\n")
        return 2
    art, scope, mode = sys.argv[1].strip(), sys.argv[2], sys.argv[3]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    slug = re.sub(r"[^a-z0-9]+", "-", art.lower()).strip("-")[:60] or "artefact"
    records = Path(".architecture-council") / "records"
    name, n = f"{today}-{slug}-{mode}.md", 2
    while (records / name).exists():
        name, n = f"{today}-{slug}-{mode}-{n}.md", n + 1
    print(f"{art} | {today} | {mode} | {scope}")
    print(name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
