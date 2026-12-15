# architecture-council

![A council run: your artefact, maturity and scope that you confirm, advisors in parallel and blind to each other, a chairman, a decision record in your project; a challenged verdict can become a standing instruction.](assets/flow.svg)

**In short:** point it at a design, an ADR, a contract, a repo or a PR. Two to eight specialist advisors review it in parallel, each from one angle, and you get one verdict with the findings that more than one of them saw. It remembers per project what you taught it.

A Claude Code skill that reviews architecture work with a council of specialist advisors. You give it a design document, an ADR, an API spec, a contract, a repository or a pull request. Each advisor reads it from one angle, in parallel, and returns a structured verdict. Then a chairman writes one synthesis, and the run is kept as a decision record in your project.

It follows Andrej Karpathy's LLM Council idea: independent advisors who do not see each other's answers, then one chairman.

## Why a council

One reviewer, human or model, tends to see what it is good at and miss the rest. Here each advisor has one lane and is told what is not its business, so they do not all say the same thing. Two advisors raising the same point on their own is a stronger signal than one advisor raising it twice.

It also does two things a single review prompt usually skips:

- **Maturity first.** A one-page concept is not judged like a finished specification. The skill classifies the artefact's maturity, and that caps how confident any advisor may be.
- **Scope first.** The artefact's own scope (what it says it covers and what it leaves out) is fixed before anyone reviews. Something correctly out of scope is not a defect.

## Three modes

| Mode | For | Who runs |
|---|---|---|
| **tactical** | design documents, API specs, business processes, data models, design ADRs | Solution Architect and Business Analyst first; you can add up to six more after their verdicts |
| **strategic** | contracts, programme or organisation decisions, ADRs with organisational impact, security plans | Enterprise Architect and Skeptic always, plus whoever the artefact touches (delivery, legal, NFRs, standards, users) |
| **operational** | a repository or a pull request | Skeptic, Software Quality and DevSecOps, plus security, dependencies, API contracts or documentation where relevant |

Rule of thumb: if it changes what gets built, it is tactical. If it changes who delivers what, and under which obligation, it is strategic. If it is code, it is operational.

Strategic mode works for a programme with several vendors and for a single organisation with its own teams. You say which in the context pack.

## The 16 advisors

Solution Architect, Business Analyst, Skeptic, Quality & Integrity, NFR Reviewer, Security Advisor, DevOps Advisor, Standards & Interoperability Specialist, Enterprise Architect, Delivery Realist, Legal/Compliance Reviewer, End-User Advocate, Software Quality Advisor, DevSecOps Advisor, Dependency Analyst, API Contract Verifier.

Each has its own prompt in `advisors/`. The Skeptic looks for load-bearing assumptions and missing alternatives, and a clean "accept" from the Skeptic is a valid outcome.

## Install

Copy this folder to `~/.claude/skills/architecture-council/`. It needs Python 3 with PyYAML (`pip install pyyaml`) and Claude Code with subagents.

## First run

Run it from the root of your project:

```
/architecture-council tactical docs/design/tenant-onboarding.md
/architecture-council strategic docs/adr/0012-move-search-to-platform-team.md
/architecture-council operational repo .
/architecture-council operational pr https://github.com/you/repo/pull/42
```

You can also just ask: "council this", "review this ADR with the architecture council".

The first run creates `.architecture-council/` in your project:

| File | What |
|---|---|
| `context.md` | The **context pack**: what the system is, its quality requirements, principles, standards, security and regulatory scope, who delivers what, the stack, the users. The advisors treat it as the truth about your project. |
| `standing-instructions.md` | Lessons the council learns when you challenge a verdict and agree it was wrong. Added only with your yes. |
| `records/` | One decision record per run. |

**Fill in the context pack before you trust a confident verdict.** With an empty pack the advisors fall back on public standards and cap their confidence. The skill offers to draft the pack from your repository; you check it before it is used. Whether to commit the folder is up to you: it often holds internal detail.

## What you get

1. **Maturity and scope,** shown to you before anyone runs, so you can correct them.
2. **One line per advisor:** position (accept, accept with conditions, reject, reject and rework, insufficient information), confidence and top finding.
3. **A synthesis and a final verdict.** The most severe position wins, the lowest confidence counts, and a lone Skeptic advises but does not block.
4. **Commentable findings:** only those raised by two or more advisors, or by the lane owner with high confidence, each with a quote from the artefact. Zero is a valid result.
5. **A decision record** in `.architecture-council/records/`.

A made-up example of what a tactical run ends with:

```
Tenant onboarding API (outline, provisional)
Scope: onboarding endpoints; billing and the identity provider out of scope.

Verdict: accept with conditions
  The flow fits the platform pattern. Before detailed design: decide who owns
  a half-finished onboarding, and give the retry rule a limit.

Commentable findings
  1. Section 4.2, "the tenant is retried until active": no limit and no owner
     for a tenant stuck half way. (Solution Architect, Business Analyst)
  2. Section 3, "admin users are created by the operator": the operator is not
     an actor anywhere else in the document. (Business Analyst, Skeptic)

Solution Architect      accept-with-conditions  provisional  retry loop without a limit
Business Analyst        accept-with-conditions  provisional  operator role undefined

Record: .architecture-council/records/2026-12-15-tenant-onboarding-tactical.md
Challenge a verdict, ask an advisor more, veto, or end?
```

After that you can challenge a verdict, ask one advisor more, veto the run, or end it. A challenge is checked first. If it holds, the council proposes a standing instruction so it does better next time.

## Cost

Every advisor is a subagent that reads the artefact and its own prompt, so cost grows with the number of advisors and the size of the artefact.

- **Tactical** is cheap by default: two advisors.
- **Strategic and operational** run four to eight advisors in parallel. In a test run, each advisor used 70,000 to 90,000 tokens, about a million for 13 advisors over two runs.
- Running the advisors on a smaller model (Sonnet, for example) works and costs much less.

## Status

`0.1.0`, beta. Tactical mode was used end to end on a large multi-vendor programme, where this council started. The generic version was tested on 15 December 2026 outside that programme: operational mode on a Swift repository (5 advisors) and strategic mode on an ADR of a one-person project (8 advisors). That test found and fixed one bug (the verdict format was missing from the advisor prompts). Expect rough edges in a first run of strategic and operational mode.

## Files

- `SKILL.md`: the orchestration Claude follows: modes, routing, phases, the verdict format.
- `advisors/`: one prompt per advisor.
- `helpers/`: Python scripts that validate the pre-pass and verdicts, aggregate them, pick out commentable findings, and name and create the records. `roster.py` is the single list of advisors and where they may run.
- `templates/`: the context pack, the standing instructions and the decision record.
