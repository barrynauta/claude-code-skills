# claude-skills

A few Claude Code skills I use every day, cleaned up for sharing. Each folder is one skill: copy it into `~/.claude/skills/` (or your agents skills folder) and adapt the paths.

The skills assume a markdown knowledge base at `~/knowledge-base` (a folder of notes searched with [qmd](https://github.com/tobi/qmd)). Change the paths if yours lives elsewhere.

| Skill | What it does |
|---|---|
| `handoff` | Ends a session with a self-contained handoff file in `~/knowledge-base/handoffs/`; a SessionStart hook loads the newest open one into the next session. |
| `teach` | Stateful teaching over many sessions: mission, lessons as HTML, learning records, spaced retrieval. Customised from Matt Pocock's `teach` skill (see Credits). |
| `teach-voice` | The phone and voice companion to `teach`, for claude.ai voice mode: reads the learning state through a qmd connector and leaves a session note for `teach` to fold in. |
| `ai-wiki` | Maintains an LLM-written AI knowledge wiki (ingest, query, lint), after Andrej Karpathy's LLM wiki pattern. |
| `architecture-council` | A council of 16 specialist advisors (solution architect, business analyst, NFR, security, delivery, standards, code quality and more) that review a design document, ADR, contract, repository or pull request in parallel and return structured verdicts, a synthesis and a decision record. Project knowledge lives in a context pack in the project, so the advisors stay generic. Needs Python 3 with PyYAML. |
| `gemini-delegate` | Hands well-scoped tasks to Gemini through the Antigravity CLI (`agy`): long-context summaries, unprimed second opinions, web research, each logged. |

## The architecture council

Run it from a project root: the first run creates `.architecture-council/` with a context pack to fill in (`context.md`: system, NFRs, standards, who delivers what, regulations, stack), standing instructions and a `records/` folder. Tactical mode starts with two advisors and offers the rest; strategic and operational modes route by what the artefact touches. See `architecture-council/SKILL.md`. It grew out of a council used on a large multi-vendor programme; the generic version is new, so expect rough edges on a first run.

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
- `ai-wiki` follows Andrej Karpathy's LLM wiki pattern.
- `architecture-council` follows Andrej Karpathy's LLM Council idea: independent advisors in parallel, then a chairman.

## Licence

MIT, see `LICENSE`.
