---
name: gemini-delegate
description: Delegate well-scoped tasks to Gemini through the Antigravity CLI (agy) via subprocess. Three commands, /delegate-summarise for long-context summarisation with line-cited claims, /delegate-second-opinion for independent design judgement (no priming), and /delegate-web for web-grounded research. Every invocation appends a one-line audit entry to delegation_log.md.
version: 0.1.0
status: active
---

# gemini-delegate

A thin delegation layer that lets Claude Code shell out to Gemini through the Antigravity CLI (`agy`, which replaced `gemini-cli` on 24 Nov 2026). Use it for three shapes of work where Gemini has an advantage: very long contexts (cheap to read), independent second opinions (different training, different framing) and web-grounded research. Outside those three, Claude Code does the work itself.

Gemini never gets KB or qmd access: it always runs in a fresh, empty temp directory with only the files you put there.

> **Status:** `0.1.0`. Smoke-tested 24 Nov 2026 on agy 1.5.16: print mode, `@file` input and web search all work.

## When to invoke

| Situation | Command |
|-----------|---------|
| Source corpus is large (about 200k tokens or more) and the output is short (under 1000 words) | `/delegate-summarise` |
| You have a strong view on a non-trivial design or judgement call and want to see if a fresh-context model frames it differently | `/delegate-second-opinion` |
| The question is "what does the current public web say about X" | `/delegate-web` |

Do **not** invoke for:
- Code edits, file writes, or anything that touches project state. Claude Code does that itself.
- Tasks where the context cost is trivial. Just answer directly.
- Anything where a subprocess round trip (about 10 s to a few minutes) is annoying.

## agy basics (verified 24 Nov 2026)

- Auth is the Antigravity login, no `GEMINI_API_KEY` needed.
- Print mode: `agy --model <id> --print-timeout 300s -p="<prompt>"`. Put the prompt **last and attached with `=`**. `agy -p --model ...` fails: `-p` swallows `--model` as its prompt.
- Stdin is **not** read as the prompt (`empty prompt` error). For large input, write a file into the temp dir and reference it as `@file.txt` in the prompt.
- agy is an agent: it reads files in its working directory and can use web search on its own. Always run it from a fresh `mktemp -d`.
- Models (`agy models`): `gemini-3.8-flash-low`, `gemini-3.8-flash-medium`, `gemini-3.8-flash-high`. Default here: `gemini-3.8-flash-medium`; use `-high` for second opinions. agy also offers Claude and GPT-OSS models: never pick those, the point is a non-Claude model.
- `--mode auto` is not available on this account (warning, falls back to default). Web search works in the default mode.
- On timeout agy prints `AGY_ERROR: {...}` on stderr, returns partial output, and **may still exit 0**. Treat any `AGY_ERROR` or `print timeout` line as a failure.
- Do not use `--dangerously-skip-permissions`.

## Preflight (once per session, before the first delegation)

```bash
command -v agy >/dev/null && agy models 2>/dev/null | grep -q '^gemini-' && echo OK
```

If this does not print `OK`, stop and tell the user:

> The Antigravity CLI (`agy`) is not available or not logged in. Run `agy` once interactively to log in, or `agy update`.

Do not retry, do not fall back to the old `gemini` CLI or another tool, do not install anything yourself. Report and stop.

## Standard invocation

```bash
WD=$(mktemp -d)
cd "$WD"
# write input files here if needed
agy --model gemini-3.8-flash-medium --print-timeout 300s -p="$PROMPT" >"$WD/out.txt" 2>"$WD/err.txt"
RC=$?
grep -qE 'AGY_ERROR|print timeout' "$WD/err.txt" "$WD/out.txt" && RC=99
```

Build `$PROMPT` with a quoted heredoc (`PROMPT=$(cat <<'EOF' ... EOF)`), never by naive string concatenation. Keep the prompt itself short; put big content in files.

---

## `/delegate-summarise <file-path-or-glob> [--words N]`

**Purpose:** Summarise a large corpus into a short, line-cited summary without spending Claude Code context on the source text.

**When:** Source is about 200k tokens or more and the summary is 1000 words or less. If the source fits comfortably, read it yourself.

**Default length:** 500 words. Override with `--words N`.

### Preparing the corpus

Concatenate the resolved files into `$WD/corpus.txt` with **line numbers added by you**, so citations are checkable:

```bash
for f in <files>; do echo "=== FILE: $f ==="; nl -ba "$f"; done > "$WD/corpus.txt"
```

Each line in corpus.txt then starts with its line number in the original file. Note the mapping so you can check citations later.

### Prompt template

```
Summarise the corpus in @corpus.txt in approximately {WORDS} words.

Each line in the corpus starts with its line number in the source file, and each file starts with a line "=== FILE: <path> ===".

CRITICAL: for every factual claim, append a citation in square brackets with the file and line range, e.g. [docs/a.md lines 412-418], or a section identifier present in the source, e.g. [docs/a.md §3.2].

If a claim cannot be cited to a specific location, do not make it. Do not invent line numbers or sections. Do not use any source other than this file, and do not search the web.
```

### Verification (mandatory before reporting)

Do **not** re-read the full corpus. Instead:

1. Pick 3 citations at random from the summary.
2. For each, read just the cited range from the original file with `Read` and `offset`/`limit`.
3. Confirm the cited content supports the claim.

Report:

```
## Summary (via Gemini)
<summary>

## Citation check
<n> of 3 cited ranges verified. <Any that did not check out: the claim and what the range actually said.>
```

A fabricated citation is the failure this command exists to catch: flag it prominently.

---

## `/delegate-second-opinion <question>`

**Purpose:** See whether a different model frames a non-trivial question differently.

### Anti-priming rule (load-bearing)

Write your own answer first and keep it **outside** the temp dir (in your reply draft or the scratchpad). Then call Gemini.

The prompt contains only the question. Not your answer, not your reasoning, no "Claude thinks X", no "I'm leaning towards Y".

The temp dir must be empty. agy reads files in its working directory on its own initiative (on 5 Oct 2026 the old gemini CLI read `claude-view.txt` and the opinion was primed). If the question needs a document, copy only that document in, never your notes on it.

### Prompt template

```
{QUESTION}
```

The question, verbatim. Model: `gemini-3.8-flash-high`.

### Presentation

```
## Claude's view
<your answer, written before calling Gemini>

## Gemini's view
<Gemini's raw response>

## Where they differ
<one paragraph, or "they substantially agree">
```

Do not edit Gemini's response.

---

## `/delegate-web <query>`

**Purpose:** Web-grounded research through agy's built-in web search.

**When:** The question is about the current public web: recent releases, pricing, latest docs, current discussion.

### Prompt template

```
Search the web and answer, with a source URL for every claim: {QUERY}
```

The fixed prefix is there because agy decides itself whether to search; without it it may answer from training data. Pass the query itself verbatim.

### Presentation

Return Gemini's output verbatim, sources included. If the answer has no URLs, say so: then it was not grounded. Do not silently present an ungrounded answer as research.

---

## Cross-cutting requirements

### Invocation logging (all three commands)

After every invocation, success or failure, append one line to `delegation_log.md` in the current working directory (the project root). Create it if missing.

```
YYYY-MM-DD HH:MM | <command> | <one-line summary of input> | <one-line summary of outcome>
```

Examples:

```
2026-11-24 14:23 | delegate-summarise | docs/architecture/*.md (380k tokens) | 500-word summary, 3/3 citations verified
2026-11-24 14:31 | delegate-second-opinion | "SSE or WebSockets for notifications?" | substantial agreement, both SSE
2026-11-24 14:47 | delegate-web | "latest @tobilu/qmd version" | 2.9.0, npm + GitHub sources
2026-11-24 15:02 | delegate-summarise | logs/incident.log | FAILED: AGY_ERROR print timeout
```

Metadata only: never the full prompt or response. In the knowledge base (not a git repo) that is fine; in a git repo, add `delegation_log.md` to `.gitignore` on first use.

### Failure mode

If `RC` is non-zero (including the `AGY_ERROR` / timeout check):

1. Show stderr to the user.
2. Log the failure.
3. Stop. Do not retry, do not switch model, do not do the task yourself instead. The user delegated on purpose and needs to know it failed.

### Clean up

Remove the temp dir afterwards (`rm -rf "$WD"`), after the citation check.

---

## What this skill is not

- Not a general-purpose Gemini wrapper. Three commands, no more.
- Not a fallback when Claude is slow or rate-limited.
- Not a way to give Gemini access to the KB: it sees only what you copy into the temp dir.
- Not a router. Claude Code decides whether to delegate.

## Open points

- Upper limit for `@file` size is untested; first real summarise run on a big corpus should note how it went.
- agy may store conversations under `~/.gemini/antigravity/conversations/`. Do not send confidential work material without the user's OK.
- The old `gemini` binary is still at `/opt/homebrew/bin/gemini`; this skill no longer uses it. Previous version: `SKILL.md.gemini-cli.bak`.
