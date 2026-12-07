#!/usr/bin/env python3
"""
extract_commentable_findings.py: filter advisor verdicts to commentable findings.

Reads a YAML stream from stdin (concatenated advisor verdicts, the same shape
the aggregator consumes), emits a YAML doc to stdout with a `commentable`
list. Each entry has the comment text, location indicators (section reference
+ verbatim quote when available), and provenance (which advisor surfaced it,
why it cleared the threshold).

Quality bar (a finding becomes commentable if ANY of the following hold):
  1. 2+ domain advisors independently surface the same finding
  2. Lane-owner advisor at `high` or `decisive` confidence AND Quality &
     Integrity also flagged something structural in that area
  3. Lane-owner advisor at `decisive` confidence alone
  4. Skeptic flagged a load-bearing assumption AND the lane-owner also touched
     the same area

Disqualifiers (never commentable, regardless of the above):
  - Skeptic surfaced reasoning that contradicts the finding
  - Confidence is `provisional` or below
  - Finding is about framing/scope rather than artefact content
  - Finding doesn't have a locatable anchor in the artefact

This helper does the structural filtering. The Chairman synthesis pass (in
SKILL.md Phase 6.5) decides the actual content of each comment, including
producing the comment text, identifying the location anchor, and writing the
provenance line. This helper validates that what the Chairman produced
conforms to the schema and quality bar.

Usage:
  cat commentable_findings.yaml | python extract_commentable_findings.py

Input shape (Chairman output):

  commentable:
    - comment: "NFR12 acceptance criteria are tautological, restate as measurable threshold"
      location:
        section: "Section 4.2, NFR Mapping Table"
        quote: "The system shall be reliable and recover from failures"
      provenance:
        advisors: ["NFR", "Quality & Integrity"]
        rule: "lane-owner-plus-qi"
        rationale: "NFR raised at high confidence; Q&I flagged structural weakness"
      severity: medium
"""

from __future__ import annotations

import sys
from typing import Any

try:
    import yaml
except ImportError:
    sys.stderr.write(
        "ERROR: pyyaml not installed. Run: pip install pyyaml --break-system-packages\n"
    )
    sys.exit(2)


VALID_RULES = {
    "two-or-more-advisors",
    "lane-owner-plus-qi",
    "lane-owner-decisive",
    "skeptic-plus-lane-owner",
}

VALID_SEVERITY = {"low", "medium", "high", "critical"}


def validate_commentable(commentable: list[dict[str, Any]]) -> list[str]:
    """Return list of error messages for the commentable findings list."""
    errors: list[str] = []

    if not isinstance(commentable, list):
        return ["'commentable' must be a list"]

    for i, finding in enumerate(commentable):
        if not isinstance(finding, dict):
            errors.append(f"commentable[{i}]: must be a dict")
            continue

        # comment
        if "comment" not in finding:
            errors.append(f"commentable[{i}]: missing 'comment'")
        elif not isinstance(finding["comment"], str) or not finding["comment"].strip():
            errors.append(f"commentable[{i}]: 'comment' must be non-empty string")

        # location
        if "location" not in finding:
            errors.append(f"commentable[{i}]: missing 'location'")
        elif not isinstance(finding["location"], dict):
            errors.append(f"commentable[{i}]: 'location' must be a dict")
        else:
            loc = finding["location"]
            if "section" not in loc:
                errors.append(f"commentable[{i}].location: missing 'section'")
            elif not isinstance(loc["section"], str) or not loc["section"].strip():
                errors.append(
                    f"commentable[{i}].location: 'section' must be non-empty string"
                )
            # quote is optional but if present must be a string
            if "quote" in loc and loc["quote"] is not None:
                if not isinstance(loc["quote"], str):
                    errors.append(
                        f"commentable[{i}].location: 'quote' must be a string or null"
                    )

        # provenance
        if "provenance" not in finding:
            errors.append(f"commentable[{i}]: missing 'provenance'")
        elif not isinstance(finding["provenance"], dict):
            errors.append(f"commentable[{i}]: 'provenance' must be a dict")
        else:
            prov = finding["provenance"]
            if "advisors" not in prov:
                errors.append(f"commentable[{i}].provenance: missing 'advisors'")
            elif not isinstance(prov["advisors"], list) or not prov["advisors"]:
                errors.append(
                    f"commentable[{i}].provenance: 'advisors' must be non-empty list"
                )
            if "rule" not in prov:
                errors.append(f"commentable[{i}].provenance: missing 'rule'")
            elif prov["rule"] not in VALID_RULES:
                errors.append(
                    f"commentable[{i}].provenance: 'rule' must be one of "
                    f"{sorted(VALID_RULES)}"
                )
            if "rationale" not in prov:
                errors.append(f"commentable[{i}].provenance: missing 'rationale'")
            elif (
                not isinstance(prov["rationale"], str) or not prov["rationale"].strip()
            ):
                errors.append(
                    f"commentable[{i}].provenance: 'rationale' must be non-empty string"
                )

        # severity
        if "severity" not in finding:
            errors.append(f"commentable[{i}]: missing 'severity'")
        elif finding["severity"] not in VALID_SEVERITY:
            errors.append(
                f"commentable[{i}]: 'severity' must be one of {sorted(VALID_SEVERITY)}"
            )

    return errors


def main() -> int:
    stream = sys.stdin.read()
    if not stream.strip():
        sys.stderr.write("ERROR: no input on stdin\n")
        return 2

    try:
        doc = yaml.safe_load(stream)
    except yaml.YAMLError as e:
        sys.stderr.write(f"ERROR: malformed YAML: {e}\n")
        return 2

    if not isinstance(doc, dict):
        sys.stderr.write("ERROR: top-level YAML must be a mapping (dict)\n")
        return 2

    if "commentable" not in doc:
        sys.stderr.write("ERROR: missing top-level key 'commentable'\n")
        return 2

    errors = validate_commentable(doc["commentable"])
    if errors:
        sys.stderr.write("COMMENTABLE FINDINGS VALIDATION FAILED:\n")
        for err in errors:
            sys.stderr.write(f"  - {err}\n")
        return 1

    count = len(doc["commentable"])
    sys.stdout.write(f"OK: {count} commentable finding(s) validated\n")
    if count == 0:
        sys.stdout.write(
            "Note: zero commentable findings. This is acceptable: strict quality "
            "bar may have filtered all candidates.\n"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
