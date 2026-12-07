---
name: ai-wiki
description: Maintain and query a personal AI knowledge wiki at ~/knowledge-base/ai/. Use when the user wants to ingest a new source into the wiki ("/wiki ingest"), query the wiki for information about AI/LLM topics ("/wiki query" or "search my AI wiki"), or run a maintenance lint pass ("/wiki lint"). Also triggers when the user says "add this to the wiki", "what does the wiki say about X", or "check my AI wiki".
---

# AI Wiki Skill

A personal AI/LLM knowledge wiki. A living, LLM-maintained reference built on the Karpathy LLM Wiki pattern.

## Wiki Location

```
~/knowledge-base/ai/
  sources/          # raw, immutable sources
    inbox/          # new sources waiting to be ingested
  wiki/
    index.md        # master index: read this first on every operation
    log.md          # append-only operation log
    concepts/
    tools/
    patterns/
    people/
    projects/
  WIKI.md           # full schema and operational rules: read before acting
```

## Before Every Operation

1. Read `~/knowledge-base/ai/WIKI.md`: it contains the full rules for page format, naming conventions, and operation workflows.
2. Read `~/knowledge-base/ai/wiki/index.md`: it is your map of what already exists.

Never act without reading both files first.

---

## Operations

### /wiki ingest

**Triggered by:** `/wiki ingest`, "add this to the wiki", "ingest this", user pastes a URL or source material.

**Steps:**
1. Read `WIKI.md` and `wiki/index.md`
2. Read the source (fetch URL, read file from `sources/inbox/`, or use pasted content)
3. Identify new concepts, tools, patterns, people not yet in the wiki
4. Create new pages in the appropriate subfolder using the page format from `WIKI.md`
5. Update existing pages that the source enriches: synthesise, do not duplicate
6. Update `wiki/index.md` with any new pages
7. Append a log entry to `wiki/log.md`: `YYYY-MM-DD | INGEST | <source> | CREATED: <pages> | UPDATED: <pages>`
8. If the source came from `inbox/`, move it to `sources/`
9. Report: pages created, pages updated, any open questions flagged

**Rules:**
- One source touches 5 to 15 pages. Do not create a per-source summary page.
- Strip noise (marketing claims, promotional content): extract reusable patterns and concepts only.
- File the source in `sources/` after ingesting.

---

### /wiki query

**Triggered by:** `/wiki query <question>`, "what does the wiki say about X", "search my AI wiki for Y".

**Steps:**
1. Read `WIKI.md` and `wiki/index.md`
2. Identify the most relevant pages for the question
3. Read those pages in full
4. Synthesise an answer with explicit references to the pages used (link format: `wiki/subfolder/page.md`)
5. Flag any gaps: concepts that should be in the wiki but aren't
6. Append a log entry: `YYYY-MM-DD | QUERY | <question summary> | PAGES: <pages consulted> | GAP: <gap if any>`

**Rules:**
- Answers reference specific wiki pages, not raw sources.
- If the wiki does not have enough to answer well, say so and suggest what source to ingest.

---

### /wiki lint

**Triggered by:** `/wiki lint`, "check the wiki", "audit the wiki".

**Steps:**
1. Read `WIKI.md` and all pages in `wiki/`
2. Produce a lint report with issues categorised as:
   - **gap**: a concept referenced but without a dedicated page
   - **orphan**: a page with no cross-references to or from other pages
   - **contradiction**: conflicting claims across pages
   - **stale**: open questions that have since been answered by other pages
3. Append a log entry: `YYYY-MM-DD | LINT | <summary of findings>`

**Rules:**
- Report only: do not modify pages during lint.
- Always ask before making any fixes from the lint report.

---

## Page Format (quick reference)

Full format is in `WIKI.md`. Minimum viable page:

```markdown
---
title: <title>
type: concept | tool | pattern | person | project
tags: [tag1, tag2]
related: [Related Page 1, Related Page 2]
sources: [source-filename.md]
updated: YYYY-MM-DD
---

# <Title>

## Summary
One paragraph.

## Core Idea
The substance.

## Relationship to Other Concepts
Named links with one-line explanations.

## Open Questions
Unresolved items.

## Sources
Source references.
```

