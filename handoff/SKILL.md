---
name: handoff
description: Write a handoff file so the next Claude Code session picks the work up automatically. Use when the user says "/handoff", "write a handoff", "let's continue tomorrow", "continue in a new session", "hand this over", "we stop here for today", or otherwise clearly ends a working session they want to resume later.
argument-hint: "What will the next session be used for?"
---

# Handoff

Unlike a handoff written to the OS temp folder, this file lives in the knowledge base and loads by itself.

If the user passed arguments, treat them as what the next session will focus on and tailor the handoff to it.

A SessionStart hook (`hooks/handoff-session-start.py` in this folder, see the README) loads the newest handoff with `status: open` from `~/knowledge-base/handoffs/` into the next session. So the file must be complete on its own: the next session knows nothing else.

## Steps

1. **Close older handoffs on the same work.** In `~/knowledge-base/handoffs/`, set `status: closed` on any open handoff this one replaces. Leave handoffs on other work open.
2. **Write the new file** `~/knowledge-base/handoffs/YYYYMMDD-HHMM-<short-slug>.md` (now, local time), with the template below. Facts only, checked in this session: paths that exist, commit hashes, numbers you measured. Mark anything not verified as such.
3. **Keep the other records in step:** if you keep a conversation log, put the handoff file in its open threads; update any topic handoff note the work already has; if you keep a work log, add a line for the handoff.
4. **Tell the user** in two or three lines: the file, the first next step, and that a new session will load it by itself.

## Template

```markdown
---
title: <what the work is, short>
description: <one sentence: where it stands and what comes next>
type: handoff
date: YYYY-MM-DD
project: <project name>
status: open
session: <conversation log file name>
---

# Handoff: <title>

## Goal
<what the user wants, in their terms, one or two sentences>

## Where it stands
<state at the end of this session: done, measured, running or stopped>

## Next steps
1. <the first concrete step, with the command or file>
2. ...

## Waiting on the user
- <questions they have not answered, commands they still have to run themselves (commit, push, logins)>

## Rules and constraints
- <session-specific rules they gave, and standing rules that matter for this work>

## Where things are
- <repos, folders, workspaces, scripts, stacks and ports, with their state>

## Suggested skills
- <skills the next session should invoke, with why>

## Links
- Conversation log: [[<log name>]]
- <topic notes, handoff notes, decks, commits, tickets>
```

## Rules

- No em-dashes or en-dashes. Plain, short sentences.
- No secrets, tokens, passwords or personal data in the file; name where they live instead.
- Do not copy what other artefacts already hold (plans, ADRs, findings, tickets, commits, diffs): reference them by path or URL.
- One handoff per piece of work. If the user works on two things, write two files.
- Never push or commit for the user; list the commands under "Waiting on the user".
