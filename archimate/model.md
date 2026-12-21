# archimate: model

The modeller's role. You write or extend an ArchiMate model so a reader sees one thing per view, and every picture on a view is backed by relationships in the model. The validator role ([`validate.md`](./validate.md)) checks your work afterwards in a fresh context.

## Inputs

What the model must show (a process description, stories, an architecture text, code read back into stories) and, where there is one, the existing model. Reuse its elements: search by name and type before you add one, so the model never holds two elements for one thing.

## Pattern: a business process view

1. **Roles as lanes.** One Business Role per party that acts. Nest its steps inside it, and add the Assignment from the role to each step: nesting alone means nothing in the model.
2. **Steps.** One Business Process per step, named verb plus object, one role per step. Order them with Triggering (or Flow where something passes between them, named after what passes).
3. **Start and end.** A Business Event triggers the first step. The last step realises an Outcome (or a Business Service when the result is offered to someone).
4. **Decisions and parallel work.** An Or Junction for a decision, with the condition as the name of each outgoing relationship; an And Junction for parallel work. One relationship type per junction.
5. **Data.** Below the lanes, the Business Objects each step reads or writes, with Access and its direction (read, write, read and write).
6. **Systems.** The Application Components (or Application Services) that support a step, with Serving to the step.
7. **One view per process.** Name the view after the process. Keep the main path readable: failure paths on the same view only when they are short, otherwise a second view.

## Other views

Use the same discipline: decide the question the view answers first (AM-C01), take only the elements that answer it, and add the relationship behind every nesting and line.

## Generated content

When a pipeline or a model writes the content, mark it so nobody takes it for the reviewed model: a prefix in every view name (for example `[generated]`), and properties on each element that say where it came from (the source ids, the commit, the tool and the date). Importing generated content into the reviewed model is a person's choice in the modelling tool.

## Before you hand over

1. Export to the Open Group Exchange Format and run `python3 {SKILL}/scripts/check_model.py <model.xml> --archi`. Fix every error.
2. Open the model in Archi and run its Validator for the relationship rules the script does not cover.
3. Hand over for validation in a fresh context.

## Rules

- Never two elements for one thing. Never a nesting without its relationship.
- Use the names of the sources; do not invent roles, steps or systems they do not have. Where a source is unclear, model what it says and list the question.
- Plain English names, no em-dashes or en-dashes.
