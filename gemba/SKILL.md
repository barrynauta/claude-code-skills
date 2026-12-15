---
name: gemba
description: Go and look at something you encountered (a deliverable, process, tool, meeting, purchase, your own project, at work or personal) and judge it Lean style - does it deliver its intent, is the value (or for personal things the joy against frustration) worth the time and money, is it done twice elsewhere, what small improvements are possible, with a five-whys root cause when something falls short. Keeps one markdown note per review in a reviews folder and finds patterns across reviews, also per person and team, always with a confirmation-bias warning. Use on "/gemba", "gemba this", "is this worth it", "does this deliver", "is this done elsewhere", or asks for a value or waste check on something.
argument-hint: "What to look at: a link, a file, a thing, or 'quick' for the short version"
---

# Gemba

In Toyota's gemba walk you go to where the work really happens and look for yourself, for waste (muda) and for what can be improved (kaizen) on the same walk. This skill does that for anything you run into, at work or in your own life. The answer may well be "this is good, leave it alone": a review that only finds waste has not looked properly.

## Two sizes

- **Quick** (the user says "quick", or it is a small thing): read the thing itself, at most one search for duplicates, three to five findings, a verdict. A few minutes.
- **Full** (a deliverable, a process, a tool, a programme, money or weeks of time): every step below.

Keep the review in proportion to the thing. A review that costs more than the thing it judges fails its own test.

## Steps

1. **Name the thing.** What it is, where it lives (link or path), area (`work` or `personal`), who made it or owns it (`people`: names written the same way every time, as in your notes; `teams`: suppliers, departments, vendors). Link people as fields only: the review judges the thing, never the person.
2. **Find the intent.** What was it supposed to do, in its own words: the ticket, the tender clause, the README, the mail that started it, your own to-do. Quote it with its source. No stated intent is a finding of its own (`intent`).
3. **Go and see.** Read or run the real thing, not a summary of it. Search your notes and files first; git history, the issue tracker, timesheets or invoices for cost.
4. **Value against cost.**
   - Work: what value did it deliver, for whom? Cost in time, money, and upkeep (who maintains it, how often it breaks). Name the opportunity cost when it is clear: what else that time could have done.
   - Personal: joy against frustration. Joy can come from how it was made (working together, learning, a good idea along the way) as well as from the result. Ask the user one short question if only they know.
   - Waste: when you find it, name its kind where one fits, from Toyota's seven wastes (muda). A hint, not a checklist. Put the kind at the start of the finding text, for example `- **cost** (number): waiting: ...`.
     - overproduction: more than anyone needs, or made before it is needed
     - waiting: people or work standing still for an answer, an approval, a build
     - transport: moving things or information between people and tools without adding value (hand-offs, copy-paste)
     - overprocessing: more polish, steps, reviews or approvals than the result needs
     - inventory: work started and not finished, backlogs, drafts nobody reads
     - motion: searching, switching between tools, looking for the latest version
     - defects: errors and the rework they cause
5. **Done elsewhere?** Search where a duplicate would really be, and say where you searched: your notes, your own repositories (`gh repo list <you>`), your organisation's catalogues of solutions (for European public services, for example: EIRA, Joinup and CAMSS) and the web. "Reuse before buy before build" (European Interoperability Framework). A duplicate found is a finding (`duplicate`); none found after a real search is worth one line too.
6. **Root cause (five whys), when something falls short.** For the most important shortfall (the intent not met, clear waste, a duplicate), ask "why?" up to five times, each answer the reason for the one before, until you reach a cause someone can act on; stop earlier when you get there. Back each step with evidence where you can, and mark guesses as impressions. Stop at a process, a rule or a missing step, not at a person ("X did not check" leads on to "why did the process let that through?"). Skip it in quick mode unless asked, and when nothing falls short. Write it in the note under `## Five whys` and add the root cause as a `cause` finding.
7. **Findings.** One line each, in this exact form, so patterns can be counted later:
   `- **kind** (evidence): text, with the source`
   - kind: `intent`, `value`, `joy`, `frustration`, `cost`, `duplicate`, `cause`, `good`, `improvement`
   - evidence: `document` (it says so somewhere, link it), `number` (measured or counted), `impression` (your or the user's read, no proof)
   - Include what is good (`good`). Never present an impression as a fact.
8. **Verdict.** One of `keep`, `improve`, `merge` (with what), `stop`, with confidence `high`, `medium` or `low` and one or two sentences why.
9. **Improvements (kaizen).** Aim the first one at the root cause when there is one. At most three, each small enough to actually do, with who could do it. Nothing to improve is a fine answer.
10. **People and teams.** If a linked person or team already has three or more reviews, run `python3 <this skill's folder>/gemba.py patterns --person "<name>"` (or `--team`) and show what it prints, its warning included. A known pattern, good or bad, is context, not evidence about this thing: judge this one on its own findings. Never copy review conclusions into notes about the person.
11. **Draft remark (optional).** Only when a finding is worth raising with someone and there is a place for it (an issue comment, a review comment, a mail). Write it in the user's own voice: short, plain, about the thing. Never post or send it.
12. **Save.** Write the note to a temporary file, run `python3 <this skill's folder>/gemba.py check <draft>`, fix what it reports, then `python3 <this skill's folder>/gemba.py save <draft>`. That writes it to the reviews folder as `YYYYMMDD_<what>.md` (default `~/knowledge-base/reviews`, or `GEMBA_REVIEWS`). Re-check date: three months ahead unless the thing suggests another moment (a release, a renewal). `gemba.py due` lists the reviews whose re-check has come; put the date in your own to-do list as well if you keep one.
13. **Answer** in a few lines: the verdict, the two or three findings that matter most, the improvements, and the note's path. Add the pattern warning whenever you mention a pattern about people or teams.

## Note template

```markdown
---
title: "Gemba: <the thing>"
description: <one sentence: the verdict and the main reason>
type: review
date: YYYY-MM-DD
project: <your project, or personal>
area: <work | personal>
what: <the thing, short; becomes the file name>
source: <link or path>
people: [<names, written the same way each time>]
teams: [<teams>]
intent: "<stated intent, quoted, or: none stated>"
verdict: <keep | improve | merge | stop>
confidence: <high | medium | low>
value: <work: what it delivered> # or for personal:
joy: <high | medium | low>
frustration: <high | medium | low>
cost: "<time, money, upkeep>"
recheck: YYYY-MM-DD
tags: [gemba, review]
---

# Gemba: <the thing>

## The thing and its intent
<what it is, where, who made it; the intent with its source>

## Findings
- **intent** (document): ...
- **good** (number): ...
- **duplicate** (impression): ...

## Five whys
<only when something falls short: why 1 ... why n, each with its evidence; the root cause>

## Verdict
<keep / improve / merge / stop, confidence, why>

## Improvements
1. ...

## Searched for duplicates
<where you looked>

## Draft remark
<only if useful; never sent>
```

Leave out `value` or `joy`/`frustration`, whichever does not apply, and `## Five whys` when nothing falls short. Link related notes with `[[note-name]]` if your notes use wiki links.

## Patterns

`python3 <this skill's folder>/gemba.py patterns` counts verdicts, findings per area, the kinds of evidence, and people and teams with three or more reviews. A pattern needs at least three reviews (`--min` to change). It always prints the warning: a pattern about people invites confirmation bias, in both directions (a team known for good work can hide a weak delivery). Show the warning every time you report such a pattern, and point to the reviews that do not fit.

## Rules

- Quote sources, never edit them.
- Review the thing, not the person.
- Facts you checked in this review only; mark anything not verified.
