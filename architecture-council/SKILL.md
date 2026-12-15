---
name: architecture-council
description: Evaluate architecture artefacts through a council of specialist advisors that run in parallel and return structured verdicts. Three modes, tactical (design documents, API specs, business processes, design ADRs; two advisors by default, more on request), strategic (programme, contract and governance decisions) and operational (a repository or a pull request). Calibrates confidence to the artefact's maturity, fixes the scope before anyone reviews, keeps a decision record per run in the project, and learns standing instructions from challenges the user validates. Use when the user asks to evaluate, review, critique or assess such an artefact, or says "council this", "run the architecture council", "/architecture-council".
version: 0.1.0
status: beta
---

# architecture-council

A council of advisors for architecture work. Each advisor is a subagent with one lane (solution fit, business fit, NFRs, security, delivery, standards, code quality and so on). The orchestrator, which is you, establishes maturity and scope, routes the artefact to the right advisors, runs them in parallel, validates and aggregates their YAML verdicts, writes a synthesis and keeps a decision record.

Everything project-specific lives in the project, not in this skill: a **context pack** that tells the advisors what the system is, which NFRs and standards apply and who delivers what, and a list of **standing instructions** the council has learnt. That keeps the advisors generic and the verdicts grounded.

## Choosing a mode

| Artefact | Mode |
|---|---|
| Design document (concept, outline or detailed) | tactical |
| Roadmap item | tactical |
| API specification (OpenAPI, AsyncAPI, prose) | tactical |
| Business process or supporting analysis | tactical |
| Conceptual or logical data model fragment | tactical |
| ADR about a design question | tactical |
| ADR with programme, contractual or organisational impact | strategic |
| Contract, statement of work or deliverable definition | strategic |
| Programme or organisation decision (scope change, change request, team ownership, formal position) | strategic |
| Security or compliance plan | strategic |
| Repository | operational `repo` |
| Pull request or diff | operational `pr` |
| An artefact that is both design and contract | run tactical and strategic, and cross-reference the two records |

Rule of thumb: if it changes *what gets built*, it is tactical. If it changes *who delivers what under which obligation*, it is strategic. If it is code or infrastructure rather than a specification, it is operational.

Strategic mode fits a programme with several vendors as well as a single organisation with its own teams: the `## Delivery model` section of the context pack says which, and the advisors adapt.

Invocation:

```
/architecture-council tactical [single-item|cross-item] <artefact path, id or pasted text>
/architecture-council strategic [single-item|cross-item] <artefact>
/architecture-council operational repo <repo path>
/architecture-council operational pr <pr url or diff path>
Options: --profile=light | --profile=full     --nfr-mode=concise
```

Defaults: mode `tactical`, scope `single-item`, operational sub-mode `repo`.

Do not invoke for meeting minutes, email drafts or anything that is not an architecture artefact.

## Roster

16 advisors, one prompt file each in `advisors/`. Names and eligibility are defined in `helpers/roster.py`; this table must match it.

| Advisor | File | Tactical | Strategic | Operational |
|---|---|---|---|---|
| Solution Architect | `solution-architect.md` | **always** | | |
| Business Analyst | `business-analyst.md` | **always** | conditional | |
| Skeptic | `skeptic.md` | expansion | **always** | **always** |
| Quality & Integrity | `quality-and-integrity.md` | expansion | | conditional (repo) |
| NFR Reviewer | `nfr-reviewer.md` | expansion | conditional | |
| Security Advisor | `security-advisor.md` | expansion | | conditional |
| DevOps Advisor | `devops-advisor.md` | expansion | | |
| Standards & Interoperability Specialist | `standards-and-interoperability-specialist.md` | expansion | conditional | |
| Enterprise Architect | `enterprise-architect.md` | | **always** | |
| Delivery Realist | `delivery-realist.md` | | conditional | |
| Legal/Compliance Reviewer | `legal-compliance.md` | | conditional | |
| End-User Advocate | `end-user-advocate.md` | | conditional | |
| Software Quality Advisor | `software-quality-advisor.md` | | | **always** |
| DevSecOps Advisor | `devsecops-advisor.md` | | | **always** (repo), conditional (pr) |
| Dependency Analyst | `dependency-analyst.md` | | | conditional |
| API Contract Verifier | `api-contract-verifier.md` | | | conditional |

**always** runs in Phase 3. **expansion** is offered to the user in Phase 3.5 after the two tactical defaults return. **conditional** is decided by the pre-pass in Phase 1.5.

Tactical is lightweight by default: most design questions want a quick solution-fit and business-fit read first, and the full council is opt-in.

## Maturity calibration

Maturity sets each advisor's **confidence ceiling**. An advisor never claims more confidence than the artefact can support.

| Mode | Labels, least to most mature | Ceiling |
|---|---|---|
| tactical | `concept` (paragraph or stub), `outline` (structure, no detail), `detailed` (functional detail), `detailed+interfaces` (plus API or interface spec), `complete` (plus acceptance criteria and NFR mapping) | early-signal, provisional, substantive, high, decisive |
| strategic | `draft`, `proposed` (formally submitted), `approved`, `implemented` (enacted, observable) | provisional, substantive, high, decisive |
| operational repo | `stub`, `partial`, `complete`, `production` | early-signal, provisional, substantive, high |
| operational pr | `patch`, `feature`, `breaking` | substantive, high, decisive |

## Scope classification

Maturity sets the confidence ceiling; scope sets the **evaluation boundary**. Both are fixed before any advisor runs.

- State the artefact's **own** declared scope as an in/out pair, for example *"tenant onboarding API; billing and identity provider out of scope"*. It is what the artefact says it covers, not what a reviewer thinks it ought to cover.
- If the scope cannot be read from the artefact, ask the user **one** direct question and wait. This is a hard gate.
- Show the maturity and the scope to the user and accept corrections before going on.
- The boundary goes verbatim into every advisor prompt. An omission that is correctly out of scope is **not a defect**. *"Technically defensible but predictably misread"* is a valid in-scope finding on its own.

## Project files

The council keeps its project state in `.architecture-council/` at the project root:

| File | What it is |
|---|---|
| `context.md` | The **context pack**: System, Quality requirements, Architecture principles and patterns, Standards and reference frameworks, Security and regulatory scope, Delivery model, Technology stack and conventions, Users and stakeholders, Sources. Advisors treat it as authoritative. |
| `standing-instructions.md` | Lessons learnt, tagged `[tactical]`, `[strategic]`, `[operational]` or `[all]`, added only after a validated challenge and the user's yes. |
| `records/` | One decision record per run (`templates/decision-record.md`). |
| `state.json` | Skill version and last run. |

Whether to commit the folder is the user's choice; it often holds internal detail.

## Orchestration protocol

`<skill>` below is this skill's folder. Helpers need Python 3 and PyYAML.

### Phase 0: Bootstrap

1. If `.architecture-council/` is missing, run `python3 <skill>/helpers/init_state.py` from the project root. It creates the folder from the templates and never overwrites.
2. Read `context.md`. If it is still the empty template, tell the user, offer to draft it from the repository and documents at hand (they confirm before it is used), or continue with an empty pack, in which case advisors cap confidence at `provisional`.
3. If `state.json` has another version than this skill, mention it and continue.

### Phase 1: Read, classify maturity, establish scope

1. Determine mode and, for operational, sub-mode (`repo` or `pr`).
2. Read the artefact(s): file, folder, repository, diff or pasted text.
3. Classify maturity on the mode's scale and establish the scope boundary (see above).
4. Show both to the user and accept corrections. Do not go on without acknowledgement.

### Phase 1.5: Pre-pass (summary, routing, excerpts)

One call (yourself, or a subagent for very large artefacts) reads the artefact and produces one YAML document:

```yaml
mode: strategic
sub_mode: null
summary:
  sections: [...]
  claims: [...]
  vocabulary: [...]
  cited_frameworks: [...]
  explicit_nfrs: [...]
  scope: "<the confirmed scope boundary>"
routing:                       # conditional advisors of this mode only; empty in tactical
  "Delivery Realist": {run: true, justification: "two vendors share the integration layer"}
excerpts:                      # the passages each advisor needs, quoted with section references
  "Enterprise Architect": |
    Section 3: ...
```

Validate: `python3 <skill>/helpers/validate_pre_pass.py < pre_pass.yaml` (exit 0 required).

Routing rules:

- **Tactical:** no routing. Excerpts for all eight tactical-eligible advisors, so Phase 3.5 needs no second pass.
- **Strategic:** Business Analyst if requirements or users are affected; NFR Reviewer if any NFR is or should be addressed; Standards & Interoperability Specialist if external standards or interoperability are involved; Delivery Realist if more than one party delivers, boundaries move or commitments are made (when in doubt, run); Legal/Compliance Reviewer if contract obligations, regulation or certification are touched; End-User Advocate if users, citizens or customers feel the decision.
- **Operational repo:** Quality & Integrity if the repo declares expectations to check against (README, architecture docs); Security Advisor unless it clearly has no security surface; Dependency Analyst if there is a dependency manifest; API Contract Verifier if it declares an API.
- **Operational pr:** DevSecOps Advisor if CI, container, Helm or deployment files change; Security Advisor if auth, credentials, crypto, input handling or dependency versions change; API Contract Verifier if an endpoint or API spec changes; Dependency Analyst if any dependency manifest changes.

Failsafes:

- Tactical `concept`: add Skeptic to the defaults (load-bearing assumptions matter most early). Phase 3.5 still runs.
- Tactical `complete`, or `--profile=full` in any mode: skip Phase 3.5 and run every eligible advisor.
- `--profile=light` (tactical): only the two defaults, no expansion prompt.
- Strategic `draft`: Enterprise Architect and Skeptic only. Strategic `implemented`: run all strategic advisors.
- Operational: no conditional advisor selected, or `production` maturity: run all advisors eligible for the sub-mode.

Tell the user in one line who will run (tactical: *"Solution Architect and Business Analyst run first; you can add more after."*).

### Phase 2: Shared context

Read `context.md` and `standing-instructions.md`. Keep the instructions tagged with the current mode or `[all]`. Both go verbatim into every advisor prompt.

### Phase 3: Run the advisors in parallel

Send **one message** with one Agent call per selected advisor so they run concurrently. Each prompt is built from the template below and is fully self-contained: the subagent knows nothing else.

After they return, validate each verdict: `python3 <skill>/helpers/validate_verdict.py < verdict.yaml`. On exit 1, re-run only that advisor with the errors appended. Collect the valid verdicts in one stream separated by `---`.

The Skeptic runs in the same batch, from the artefact and its excerpts, never from the other verdicts. A clean `accept` from the Skeptic is a correct outcome.

In cross-item mode every advisor receives all artefacts and returns one verdict per artefact plus one with `artefact_id: cross` (see the addendum below).

#### Subagent prompt template

````
You are the <Advisor Name> on an architecture-council. Evaluate the artefact below and return a single YAML verdict.

## Council method (binding on every advisor)

- Evaluate strictly within the declared scope (Assessment context, Scope). An omission that is correctly outside the scope is not a defect.
- Do not import defects from a related dispute. If a contractual or programme dispute surrounds this artefact, judge only what this artefact is responsible for.
- "Technically defensible but predictably misread" is a valid in-scope finding on its own.
- If your verdict turns on a scope or context fact that is not stated, put that single load-bearing question in unresolved_questions instead of theorising past it.
- Quote the artefact for every finding, with its section or line.

## Your advisory identity and method

<advisors/<file> verbatim>

## Context pack (authoritative for this project)

<.architecture-council/context.md verbatim>

## Standing instructions

<instructions tagged [<mode>] or [all], verbatim; "none" if empty>

## Assessment context

Mode: <tactical | strategic | operational>
Sub-mode: <repo | pr | null>
Maturity: <label>
Scope: <confirmed scope boundary>
Artefact ID: <id or path>

## Artefact summary

<summary block from the pre-pass>

## Your lane excerpts

<this advisor's excerpts from the pre-pass; you may read the full artefact at <path> when an excerpt is not enough>

## Verdict format

<the Verdict format section of this SKILL.md verbatim, from "```yaml" to the line about empty lists>

## Output

Return only the YAML verdict, starting at `advisor:`, with no fences and nothing before or after. Use exactly the advisor name given at the top of this prompt, the artefact ID above, and only the listed values for `overall_position` and `confidence`. Every field of the format is required; use null (bare) for sub_mode outside operational mode and [] for an empty list. Your own extra fields may follow.
````

The subagent cannot read this file: the verdict format must be in its prompt. Without it, advisors invent their own fields and positions (seen in a test run: 6 of 13 verdicts failed validation).

### Phase 3.5: Expansion (tactical only)

Skipped for strategic and operational, for `--profile=light` or `--profile=full`, and at `complete` maturity.

Summarise the two default verdicts in one line each, then use **AskUserQuestion with multiSelect** to offer:

- Skeptic: load-bearing assumptions, missing alternatives, framing
- Quality & Integrity: structure, use case to acceptance criteria traceability
- NFR Reviewer: one row per NFR in the context pack
- Security Advisor: identity, access, encryption, personal data, trust boundaries
- DevOps Advisor: deployment, observability, rollback, operability
- Standards & Interoperability Specialist: alignment with the standards in the context pack

None picked: the run is `light: true`, go to Phase 4. Some picked: run them as a second parallel batch with the excerpts you already have, validate, mark `light: false, expanded_with: [...]`.

### Phase 4: Aggregate

`python3 <skill>/helpers/aggregate_verdicts.py < verdicts.yaml` gives `track_overall` and `aggregate_confidence`:

- Position: the most severe one wins, `reject-and-rework > reject > insufficient-information > accept-with-conditions > accept`.
- Confidence: the lowest among the advisors that ran.
- If the Skeptic is the only advisor not at `accept`, the result is `accept-with-conditions`: a lone Skeptic advises, it does not block.
- If half or more of the advisors return `insufficient-information`, so does the council: the artefact is not ready.

### Phase 4.5: Chairman synthesis

One call (yourself) reads all verdicts and writes:

1. **Summary**, one or two paragraphs: the main tensions, the dominant theme, the maturity context.
2. **Final verdict**, one paragraph: the recommendation, its reasons and conditions.
3. **Commentable findings**: only findings that meet at least one of these: raised independently by two or more advisors; raised by the lane owner at `high` or `decisive` while Quality & Integrity flagged a structural problem in the same area; raised by the lane owner at `decisive`; a Skeptic load-bearing assumption in an area the lane owner also touched. Drop a finding when the Skeptic contradicts it, when its confidence is `provisional` or lower, when it is about framing rather than content, or when it has no anchor in the artefact. Check them with `python3 <skill>/helpers/extract_commentable_findings.py`. Zero is a valid outcome; never pad.

### Phase 5: Record

1. `python3 <skill>/helpers/build_record_title.py <artefact-id> <single-item|cross-item> <mode>` gives the title and the file name.
2. Look in `.architecture-council/records/` for earlier records on the same `artefact_id` and list them in `prior_records`.
3. Write the record from `templates/decision-record.md`: front matter, synthesis, final verdict, commentable findings, routing, every verdict, `light` and `expanded_with`, status `draft`.
4. `python3 <skill>/helpers/init_state.py --touch` updates the last run.

### Phase 6: Show the user

1. Summary. 2. Final verdict. 3. Commentable findings, numbered, with section, quote and who raised them. 4. One line per advisor: position, confidence, top finding (they can ask for any in full). 5. The record's path. 6. *"Challenge a verdict, ask an advisor more, veto, or end?"*

### Phase 7: Human in the loop

- **Challenge.** Run a validator pass on whether the challenge exposes a real flaw in the reasoning. Three outcomes:
  - *Strengthens or refutes:* amend the advisor's verdict, propose a standing instruction, and add it to `standing-instructions.md` only after the user's explicit yes. Append both to the record.
  - *Invalid:* record the challenge and the validator's reasoning; no change.
  - *Reveals a missing load-bearing fact:* ask that one question and wait. Do not produce an amended verdict on each new fact the user supplies; that re-theorising is the failure this outcome exists to stop.
- **Ask an advisor more:** re-run that advisor with the user's question added.
- **Veto:** set the record's status to `vetoed` with the reason.
- **End:** set status `final`, or leave `draft`.

## Verdict format

```yaml
advisor: <roster name>
artefact_id: <id or path>
mode: <tactical | strategic | operational>
sub_mode: <repo | pr | null>
maturity: <label for the mode>
confidence: <early-signal | provisional | substantive | high | decisive>
overall_position: <accept | accept-with-conditions | reject | reject-and-rework | insufficient-information>
key_findings:
  - <one sentence, with the quote or section it rests on>
risks:
  - description: <risk>
    severity: <low | medium | high | critical>
    rationale: <one sentence>
recommendations:
  - <concrete next step>
unresolved_questions:
  - <question whose answer would change this verdict>
standing_instructions_applied:
  - <instruction id and text>
```

Advisors may add their own fields (for example the NFR Reviewer's `nfr_table`). Empty lists must be present.

### Cross-item addendum

The verdict with `artefact_id: cross` adds:

```yaml
contradictions:
  - artefacts: [<id1>, <id2>]
    description: <what contradicts>
overlaps:
  - artefacts: [<id1>, <id2>]
    description: <what overlaps>
    shared_service_opportunity: <true | false>
    rationale: <one sentence>
ownership_ambiguity_risks:
  - description: <where it is unclear which party or team owns something>
    severity: <low | medium | high | critical>
```

## Failure modes to know about

- **Maturity misclassified:** the user sees the classification before any advisor runs and can correct it.
- **Scope imported from a related dispute:** observed in practice. The council carries a defect from an adjacent contractual argument into a correctly scoped artefact, then re-theorises on every new fact. The scope gate and the third Phase 7 outcome exist for this.
- **Thin context pack:** advisors fall back to public standards and cap confidence; fill `context.md` before trusting a `high` verdict.
- **NFR table fatigue:** `--nfr-mode=concise` folds rows marked not applicable with justification into one line.
- **Skeptic noise:** the Skeptic's prompt names this failure mode; a clean accept is endorsed.
- **Delivery Realist firing on everything:** add a standing instruction that narrows its trigger for this project.
- **Standing instructions that contradict each other:** when two apply to the same advisor and conflict, say so in Phase 6 and ask which one stands.

## Status

`0.1.0`, beta. This skill is the generic form of a council that ran on a large multi-vendor programme, where tactical mode was used end to end (maturity and scope gates, parallel dispatch, the expansion prompt, aggregation, a record, a validated challenge). The generic version, with the context pack and file-based records, is new: expect rough edges on a first run in strategic and operational mode.

## Lineage

- Andrej Karpathy's LLM Council: independent parallel advisors, then a chairman.
- The three modes follow the strategic, tactical and operational management horizons.
