# Context pack

The advisors of the architecture-council treat this file as the authoritative description of the project. Fill in what you know; leave a section empty rather than guess. An advisor whose section is empty says so and caps its confidence at `provisional`.

Keep it short: links to the real documents under `## Sources` beat copying them in.

## System

What the system is for, its scope (in and out), its main actors, and a short glossary of project terms.

## Quality requirements

The project's non-functional requirements, one per line or row: id, name, definition, measurable criterion. Example: `NFR-02 Availability: 99.5% monthly, scheduled maintenance excluded`. If the project has none, write "none, use ISO/IEC 25010" and the NFR Reviewer uses the ISO/IEC 25010 quality model instead.

## Architecture principles and patterns

Agreed principles and patterns, where the ADRs live, decisions that are settled and should not be reopened.

## Standards and reference frameworks

External standards and frameworks the system must align with, with versions (for example OpenAPI 3.1, DCAT-AP 3, HL7 FHIR R4, OGC API, W3C Verifiable Credentials 2.0, a national interoperability framework).

## Security and regulatory scope

Security baseline (for example OWASP ASVS level 2), regulations that apply (for example GDPR, NIS2, the AI Act, sector rules), certification targets, data classification.

## Delivery model

Who delivers what. Write the shape that fits:

- **Several parties** (vendors, contractors, partners): the parties and their boundaries, who can commit each party, contract obligations and deliverables.
- **One organisation** (in-house teams, or a single team): the teams and what each owns, who decides on scope, budget and roadmap, and how work is agreed between teams.

In both cases: the definition of done and the quality gates (coverage threshold, static analysis and dependency scanners, review rules).

## Technology stack and conventions

Languages, frameworks, data stores, messaging, CI/CD, deployment platform, coding and documentation conventions.

## Users and stakeholders

User groups and their needs, accessibility target (for example WCAG 2.2 AA), user rights the system must honour (data portability, consent, offboarding), communication obligations.

## Sources

Links or paths to the authoritative documents behind the sections above. Advisors read them when they can reach them.
