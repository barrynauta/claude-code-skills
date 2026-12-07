#!/usr/bin/env python3
"""init_state.py: bootstrap the council folder in the current project (Phase 0a).

Creates, without overwriting anything that exists:

    .architecture-council/
      state.json                  version and last run
      context.md                  the context pack, from templates/context.md
      standing-instructions.md    from templates/standing-instructions.md
      records/                    decision records, one markdown file per run

    python3 <skill>/helpers/init_state.py            # prints what it created
    python3 <skill>/helpers/init_state.py --touch    # only update last_run in state.json
"""
from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

VERSION = "0.1.0"
SKILL = Path(__file__).resolve().parent.parent
HOME = Path(".architecture-council")


def main() -> int:
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    state_file = HOME / "state.json"
    if "--touch" in sys.argv:
        state = json.loads(state_file.read_text()) if state_file.exists() else {}
        state.update(last_run_iso=now, version=state.get("version", VERSION))
        state_file.write_text(json.dumps(state, indent=2) + "\n")
        return 0
    created = []
    (HOME / "records").mkdir(parents=True, exist_ok=True)
    for name in ("context.md", "standing-instructions.md"):
        target = HOME / name
        if not target.exists():
            shutil.copy(SKILL / "templates" / name, target)
            created.append(str(target))
    if not state_file.exists():
        state_file.write_text(json.dumps({"version": VERSION, "created_iso": now, "last_run_iso": None}, indent=2) + "\n")
        created.append(str(state_file))
    print("created: " + (", ".join(created) if created else "nothing, the council folder exists"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
