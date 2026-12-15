# gemba

![現場 gemba: go and see where the work happens. 無駄 muda: find the waste. 改善 kaizen: change for the better.](assets/banner.svg)

A Claude Code skill for a Lean review of anything you run into: a deliverable, a process, a tool, a meeting, a purchase or a hobby project.

In Toyota's gemba walk you go to where the work happens and look for yourself. You look for waste (muda) and for what can be improved (kaizen) on the same walk. This skill does the same, and "keep it, it is good" is a valid outcome.

## What a review asks

1. **Intent:** does it deliver what it was meant to do? No stated intent is a finding too.
2. **Value against cost:** is the value worth the time, money and upkeep? For personal things: joy against frustration.
3. **Done elsewhere?** It searches your notes, your repositories, catalogues and the web, and says where it looked.
4. **Root cause:** five whys when something falls short. It stops at a process, not at a person.
5. **Kaizen:** at most three small improvements.

The verdict is **keep**, **improve**, **merge** or **stop**, with a confidence. Every finding says what it rests on: a document, a number or an impression.

## Install

Copy this folder to `~/.claude/skills/gemba/`. It needs Python 3 and no packages.

Reviews are saved in `~/knowledge-base/reviews/`. To use another folder, set `GEMBA_REVIEWS`.

## Use

In Claude Code:

```
/gemba our onboarding checklist
/gemba quick the new coffee machine
```

You can also say "is this worth it?" or "does this deliver?". **Quick** mode is for small things. A review should never cost more than the thing it judges.

The script:

```
python3 gemba.py check draft.md          # check the note format
python3 gemba.py save draft.md           # save it as YYYYMMDD_<what>.md in the reviews folder
python3 gemba.py due --days 7            # reviews whose re-check date comes within a week
python3 gemba.py patterns                # verdicts and findings over all reviews
python3 gemba.py patterns --team "Vendor A"
```

## People and patterns

A review can link people and teams, but only as fields. It judges the thing, never the person. A person or team needs three or more reviews before they count as a pattern. Every such pattern comes with a warning about confirmation bias, for good patterns as much as for bad ones: a team known for strong work can hide a weak delivery.

## Background

- **Muda, the seven wastes, and the five whys** come from the Toyota Production System: Taiichi Ohno, *Toyota Production System: Beyond Large-Scale Production* (1978, in English 1988). The seven wastes are overproduction, waiting, transport, overprocessing, inventory, motion and defects. The skill uses them as hints to name a waste, not as a checklist.
- **Gemba and kaizen together** follow Masaaki Imai, *Gemba Kaizen: A Commonsense Approach to a Continuous Improvement Strategy* (1997, 2nd edition 2012). His earlier *Kaizen: The Key to Japan's Competitive Success* (1986) brought the term to the West.
- **What is different here:** Lean was made for the factory floor. This skill asks the same questions of knowledge work and personal things, and adds joy against frustration, which is not part of Lean.

## Files

- `SKILL.md`: the steps Claude follows and the note template.
- `gemba.py`: checks, saves, due re-checks and pattern counts.
