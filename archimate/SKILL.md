---
name: archimate
description: Validate and write ArchiMate 3.x models and views, in the Open Group Exchange Format that Archi and most tools import: a script for the mechanical checks (references, types, certain metamodel errors, schema load through Archi) and a validator role for the judgement checks (does the view answer its question, naming, nesting, layering, traceability), plus a modeller role with a business process view pattern. Use when the user says "check this ArchiMate model", "validate this view", "is this relationship allowed", "model this process in ArchiMate", or hands over an exchange-format XML or an Archi model.
---

# archimate

What I know about checking and writing ArchiMate models, in one place. A person uses it by hand; a pipeline that writes or checks ArchiMate (a spec factory, a retro-documentation step) can point its agents at the same files, so there is one copy.

`{SKILL}` below is this folder. ArchiMate is a registered trademark of The Open Group. This skill describes how I use the notation; it does not reproduce the specification, and for the full relationship table the specification and Archi's Validator are the authority.

## Roles

Each role is a separate file, and a role never sees the reasoning of another. Load only the file of the role you play.

| Role | File |
|---|---|
| Validate: find what is wrong or unclear in a model or view, with evidence and a question; never fix | [`validate.md`](./validate.md) |
| Model: write or extend a model or view, starting with a business process view | [`model.md`](./model.md) |

Whoever wrote a model does not validate it: run the validation in a fresh context that never saw the writing.

## The script

```bash
python3 {SKILL}/scripts/check_model.py model.xml            # mechanical checks
python3 {SKILL}/scripts/check_model.py model.xml --archi    # also import with Archi's command line
python3 {SKILL}/scripts/check_model.py model.xml --json     # for a pipeline
```

It reads the Open Group Exchange Format (in Archi: File > Export > Model to Open Exchange File). The codes are in the script's header and in `validate.md`. Exit code 1 on any error. Needs only Python 3; `--archi` needs Archi installed (set `ARCHI` if it is not in `/Applications`).

What the Archi import proves: the file is valid against the exchange schema and loads. What it does not prove: that the relationships are allowed. Archi's command-line import accepts relationships the metamodel forbids, so the script flags the ones that are certainly wrong, and for the rest you run Archi's Validator on the imported model.

Tests: `python3 -m pytest -q {SKILL}/scripts/tests`.

## Using it in a pipeline

Pin the skill at a commit of this repository, so a change here never changes a running pipeline silently. Give an agent only the role file it plays and the files it may read; it needs no other part of the skill.
