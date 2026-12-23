# claude-skills

[![License](https://img.shields.io/github/license/barrynauta/claude-code-skills)](LICENSE) ![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white) [![Claude Code](https://img.shields.io/badge/Claude_Code-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)

A few Claude Code skills I use every day, cleaned up for sharing. Each folder is one skill: copy it into `~/.claude/skills/` (or your agents skills folder) and adapt the paths.

The skills assume a markdown knowledge base at `~/knowledge-base` (a folder of notes searched with [qmd](https://github.com/tobi/qmd)). Change the paths if yours lives elsewhere.

| Skill | What it does |
|---|---|
| `handoff` | Ends a session with a self-contained handoff file in `~/knowledge-base/handoffs/`; a SessionStart hook loads the newest open one into the next session. |
| `teach` | Stateful teaching over many sessions: mission, lessons as HTML, learning records, spaced retrieval. Customised from Matt Pocock's `teach` skill (see Credits). |
| `teach-voice` | The phone and voice companion to `teach`, for claude.ai voice mode: reads the learning state through a qmd connector and leaves a session note for `teach` to fold in. |
| `architecture-council` | A council of 16 specialist advisors (solution architect, business analyst, NFR, security, delivery, standards, code quality and more) that review a design document, ADR, contract, repository or pull request in parallel and return structured verdicts, a synthesis and a decision record. Project knowledge lives in a context pack in the project, so the advisors stay generic. Needs Python 3 with PyYAML. |
| `gemba` | Goes and looks at anything you run into, at work or in your own life, Lean style: does it deliver its intent, is the value (or the joy against the frustration) worth the time and money, is it done elsewhere, what is the root cause when it falls short (five whys), and what two or three small improvements are possible. One markdown note per review; `gemba.py` counts patterns across reviews, also per person and team, always with a warning about confirmation bias. Python 3, no packages. |
| `archimate` | Validates and writes ArchiMate 3.x models in the Open Group Exchange Format: a script for the mechanical checks (references, types, the metamodel errors that are certain, a schema load through Archi), a validator role for the judgement checks and a modeller role with a business process view pattern. Needs Python 3; Archi optional. |
| `gemini-delegate` | Hands well-scoped tasks to Gemini through the Antigravity CLI (`agy`): long-context summaries, unprimed second opinions, web research, each logged. |

## The architecture council

Run it from a project root: the first run creates `.architecture-council/` with a context pack to fill in (`context.md`: system, NFRs, standards, who delivers what, regulations, stack), standing instructions and a `records/` folder. Tactical mode starts with two advisors and offers the rest; strategic and operational modes route by what the artefact touches. See `architecture-council/SKILL.md`. It grew out of a council used on a large multi-vendor programme; the generic version is new, so expect rough edges on a first run.

## Gemba

In Toyota's gemba walk you go to where the work happens and look for yourself, for waste (muda) and for what can be improved (kaizen) on the same walk. The skill does that for a deliverable, a process, a tool, a purchase or a hobby project, and "keep it, it is good" is a valid outcome. Reviews go to `~/knowledge-base/reviews` (or `GEMBA_REVIEWS`) in a fixed format, so `gemba.py patterns` can count verdicts and findings, and `gemba.py due` lists the reviews whose re-check date has come. Reviews link people and teams as fields only: they judge the thing, never the person, and every pattern about people comes with a confirmation-bias warning, for good patterns as much as for bad ones.

## The handoff hook

`handoff/hooks/handoff-session-start.py` is a Claude Code SessionStart hook. Add it to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "SessionStart": [
      {"hooks": [{"type": "command", "command": "python3 ~/.claude/skills/handoff/hooks/handoff-session-start.py"}]}
    ]
  }
}
```

## Connectors

`teach-voice` and the voice page in `teach` expect two MCP connectors on claude.ai: a qmd server for reading the knowledge base, and a small note-writing server with an `add_note` tool. Neither is part of this repo; any server with equivalent tools works.

## Credits

- `teach` is adapted from the `teach` skill in [mattpocock/skills](https://github.com/mattpocock/skills), MIT License, Copyright (c) 2026 Matt Pocock.
- `architecture-council` follows Andrej Karpathy's LLM Council idea: independent advisors in parallel, then a chairman.

## Licence

MIT, see `LICENSE`.
