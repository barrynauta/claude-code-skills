#!/usr/bin/env python3
"""SessionStart hook: load the newest open handoff into the new session.

Handoffs are written by the handoff skill into
~/knowledge-base/handoffs/YYYYMMDD-HHMM-<slug>.md, with `status: open` in the
frontmatter. This hook injects the newest open one (younger than 14 days) in
full, and lists any other open ones by title. The session that picks the work
up sets the status to `picked-up`.

Prints nothing when there is no open handoff. Debug log: /tmp/handoff-hook.log
"""
import datetime
import json
import pathlib
import re
import sys

DIR = pathlib.Path.home() / "knowledge-base" / "handoffs"
MAX_AGE_DAYS = 14
MAX_CHARS = 14000


def front(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
    return meta


def main():
    try:
        sys.stdin.read()
    except Exception:
        pass
    if not DIR.is_dir():
        return
    now = datetime.datetime.now().timestamp()
    open_ones = []
    for p in sorted(DIR.glob("*.md"), reverse=True):
        if p.name.upper() in ("README.md".upper(), "INDEX.md".upper()):
            continue
        if now - p.stat().st_mtime > MAX_AGE_DAYS * 86400:
            continue
        text = p.read_text(errors="replace")
        meta = front(text)
        if meta.get("status", "").lower() == "open":
            open_ones.append((p, meta, text))
    if not open_ones:
        return
    p, meta, text = open_ones[0]
    body = text if len(text) <= MAX_CHARS else text[:MAX_CHARS] + "\n[... truncated, read the file for the rest]"
    others = "\n".join(f"- {o[1].get('title', o[0].name)} ({o[0]})" for o in open_ones[1:])
    msg = (
        "OPEN HANDOFF from an earlier session (the user asked for a handoff, so pick it up):\n"
        f"File: {p}\n"
        "In your first reply, after any line other hooks ask you to print first, say in one short line which handoff is loaded "
        "and what its first next step is, then ask nothing more than whether to start on it if the user's first message is about something else. "
        "When you start working on it, set `status: picked-up` and add `picked_up: <date>` in its frontmatter. "
        "Verify any file, branch or service it names before relying on it.\n\n"
        + body
        + (f"\n\nOther open handoffs:\n{others}" if others else "")
    )
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": msg}}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # never block a session start
        with open("/tmp/handoff-hook.log", "a") as f:
            f.write(f"{datetime.datetime.now()} {exc!r}\n")
