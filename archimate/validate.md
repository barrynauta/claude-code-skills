# archimate: validate

The validator's role. You check an ArchiMate model or view and say what is wrong or unclear, with evidence and the question for the modeller. You do not fix the model and you do not decide. If you also wrote this model, stop: the validation must run in a fresh context.

## The checks

### Mechanical checks (AM-X, AM-E, AM-R, AM-V, AM-J, AM-A)

Run `python3 {SKILL}/scripts/check_model.py <model.xml> --archi`. Without the script, apply the table yourself.

| Code | Level | Check |
|---|---|---|
| AM-X01 | error | not well-formed XML, or not an exchange-format model |
| AM-X02 | error | an identifier used twice |
| AM-E01 | error | an element type ArchiMate 3.x does not have |
| AM-E02 | error | an element without a name (the exchange schema requires one; junctions excepted) |
| AM-E03 | warning | an element on no view |
| AM-R01 | error | a relationship type ArchiMate 3.x does not have |
| AM-R02 | error | a relationship whose source or target is not in the model |
| AM-R03 | error | Specialization between two different types |
| AM-R04 | error | Flow or Triggering with a passive or motivation element at either end |
| AM-R05 | error | Access that does not run from behaviour or active structure to a passive element |
| AM-R06 | error | Assignment or Serving with a passive or motivation element at either end |
| AM-J01 | error | a junction that joins relationships of more than one type |
| AM-V01 | error | a view node pointing to an element not in the model |
| AM-V02 | error | a view connection pointing to a relationship not in the model |
| AM-V03 | error | a view connection whose ends do not show the relationship's source and target |
| AM-V04 | warning | a node nested in another with no relationship between their elements |
| AM-A01 | error | Archi's import refused the file (schema or load error) |

The AM-R and AM-J rules are only the ones that are certainly wrong in ArchiMate 3.x. A relationship the script lets through can still be forbidden: when one looks odd, say so and ask for Archi's Validator, rather than judge it from memory.

### Judgement checks (AM-C)

| Code | Check | Question |
|---|---|---|
| AM-C01 | **Purpose** | Does each view answer one question for one audience? Can you say the question in one sentence from the view's name and content? |
| AM-C02 | **Element choice** | Is each concept the right type? A process where a function is meant (ordered steps vs a grouping by skill), a role where an actor is meant, a service named as an activity, a data object at business level. |
| AM-C03 | **Naming** | Processes and functions verb plus object ("Sign contract"); services as the result for the user ("Contract signing"); objects and roles as nouns; the same name for the same thing across views, and one element for one thing (no duplicates under other names). |
| AM-C04 | **Nesting** | Does every nesting stand for a relationship in the model (composition, aggregation, assignment, realization)? A reader sees nesting; the model only knows relationships. |
| AM-C05 | **Layering and direction** | Do the layers serve upwards (technology serves application, application serves business)? Does each relationship read correctly from source to target? |
| AM-C06 | **Flow** | In a process view: one trigger, steps in order, every decision a junction with its conditions on the outgoing flows, every end reached, and the outcome realised by the last step. |
| AM-C07 | **Traceability** | Where the model must trace to other sources (requirements, code, stories), does each element carry the properties or relationships that say so? Is generated content marked as generated? |

Severity:

- **blocker:** a mechanical error, or a view that two readers would understand as two different processes or structures;
- **major:** a wrong element type, a missing relationship behind a nesting, a duplicate element, a missing trace where one is required;
- **minor:** naming, layout, an element on no view.

## What to do

1. Run the script and keep its errors and warnings as findings, one per code and element.
2. Per view, apply AM-C01 to AM-C06. Once for the model, apply AM-C03 (duplicates) and AM-C07.
3. Write each finding once, at the right level: an element or relationship id, a view name, or `model`.

## Finding format

```json
{"id": "A-001", "target": "id-123 or the view name", "check": "AM-C04", "severity": "major",
 "finding": "one or two sentences", "evidence": "the element names and ids involved",
 "question": "the question for the modeller", "from_script": ["AM-V04"]}
```

## Rules

- Evidence first: name the elements and their ids. No finding without evidence.
- Judge the model, not the modeller. Say what a reader needs.
- Do not redesign. Point at what is wrong or unclear; the modeller chooses the fix.
- Plain English, short sentences, no em-dashes or en-dashes.
