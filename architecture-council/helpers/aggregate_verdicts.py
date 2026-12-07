#!/usr/bin/env python3
"""
aggregate_verdicts.py: compute overall council position and aggregate confidence.

Reads YAML verdicts from stdin (one per advisor, separated by `---` document
markers), emits a single YAML doc to stdout with:
  - track_overall: aggregate position (mode-agnostic key; written to the decision record)
  - aggregate_confidence: aggregate confidence
  - advisor_count: number of verdicts processed
  - per_advisor: map of advisor name to (position, confidence) for traceability

Aggregation rule (priority order, highest wins):
  reject-and-rework > reject > insufficient-information > accept-with-conditions > accept

  track_overall = position of the highest-severity advisor verdict

Special rules:
  - Skeptic exception: if only the Skeptic advisor produced a non-accept verdict
    and all other advisors accepted, track_overall = accept-with-conditions
    (Skeptic finding is advisory, not blocking).
  - Majority-abstention rule: if ≥50% of advisors emitted insufficient-information,
    track_overall = insufficient-information regardless of other verdicts.

Aggregate confidence is the lowest individual confidence (the council is only
as decisive as its weakest advisor). Confidence ordering:
  early-signal < provisional < substantive < high < decisive

Usage:
  cat verdicts.yaml | python aggregate_verdicts.py
  python aggregate_verdicts.py < verdicts.yaml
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


CONFIDENCE_ORDER = [
    "early-signal",
    "provisional",
    "substantive",
    "high",
    "decisive",
]

VALID_POSITIONS = {
    "accept",
    "accept-with-conditions",
    "reject",
    "reject-and-rework",
    "insufficient-information",
}


POSITION_PRIORITY = [
    "accept",
    "accept-with-conditions",
    "insufficient-information",
    "reject",
    "reject-and-rework",
]


def aggregate_position(
    verdicts: list[dict[str, Any]],
) -> tuple[str, list[str]]:
    """Apply the aggregation rules described in the module docstring.

    Returns (overall_position, list_of_applied_rules) for traceability.
    """
    if not verdicts:
        return "insufficient-information", ["no-verdicts"]

    positions = [v["overall_position"] for v in verdicts]
    applied_rules: list[str] = []

    # Majority-abstention rule: ≥50% insufficient-information → insufficient-information
    insuf_count = positions.count("insufficient-information")
    if insuf_count >= len(positions) / 2:
        applied_rules.append("majority-abstention")
        return "insufficient-information", applied_rules

    # Skeptic exception: if Skeptic is the ONLY non-accept advisor, downgrade to
    # accept-with-conditions rather than propagating the Skeptic's higher position.
    non_accept_advisors = [
        v["advisor"]
        for v in verdicts
        if v["overall_position"] not in ("accept", "insufficient-information")
    ]
    if (
        len(non_accept_advisors) == 1
        and non_accept_advisors[0].lower() in ("skeptic", "the skeptic")
    ):
        applied_rules.append("skeptic-exception")
        return "accept-with-conditions", applied_rules

    # Standard priority rule: highest-priority position wins.
    highest = max(
        positions,
        key=lambda p: POSITION_PRIORITY.index(p) if p in POSITION_PRIORITY else -1,
    )
    applied_rules.append("priority-rule")
    return highest, applied_rules


def aggregate_confidence(confidences: list[str]) -> str:
    """Lowest confidence wins. Council is only as decisive as the weakest advisor."""
    if not confidences:
        return "early-signal"
    indices = [
        CONFIDENCE_ORDER.index(c) for c in confidences if c in CONFIDENCE_ORDER
    ]
    if not indices:
        return "early-signal"
    return CONFIDENCE_ORDER[min(indices)]


def parse_verdicts(stream: str) -> list[dict[str, Any]]:
    """Parse a multi-document YAML stream into a list of verdict dicts."""
    docs = list(yaml.safe_load_all(stream))
    return [d for d in docs if d is not None]


def validate_verdict(verdict: dict[str, Any], idx: int) -> list[str]:
    """Return a list of error messages for this verdict; empty if valid."""
    errors = []
    advisor = verdict.get("advisor", f"<verdict {idx}>")

    if "advisor" not in verdict:
        errors.append(f"verdict {idx}: missing required field 'advisor'")
    if "overall_position" not in verdict:
        errors.append(f"{advisor}: missing required field 'overall_position'")
    elif verdict["overall_position"] not in VALID_POSITIONS:
        errors.append(
            f"{advisor}: invalid overall_position "
            f"'{verdict['overall_position']}' (must be one of {sorted(VALID_POSITIONS)})"
        )
    if "confidence" not in verdict:
        errors.append(f"{advisor}: missing required field 'confidence'")
    elif verdict["confidence"] not in CONFIDENCE_ORDER:
        errors.append(
            f"{advisor}: invalid confidence "
            f"'{verdict['confidence']}' (must be one of {CONFIDENCE_ORDER})"
        )
    return errors


def main() -> int:
    stream = sys.stdin.read()
    if not stream.strip():
        sys.stderr.write("ERROR: no input on stdin\n")
        return 2

    try:
        verdicts = parse_verdicts(stream)
    except yaml.YAMLError as e:
        sys.stderr.write(f"ERROR: malformed YAML on stdin: {e}\n")
        return 2

    if not verdicts:
        sys.stderr.write("ERROR: no verdicts found in input\n")
        return 2

    all_errors = []
    for idx, v in enumerate(verdicts):
        all_errors.extend(validate_verdict(v, idx))

    if all_errors:
        sys.stderr.write("VALIDATION ERRORS:\n")
        for err in all_errors:
            sys.stderr.write(f"  - {err}\n")
        return 1

    confidences = [v["confidence"] for v in verdicts]
    overall, rules = aggregate_position(verdicts)

    result = {
        "track_overall": overall,
        "aggregate_confidence": aggregate_confidence(confidences),
        "advisor_count": len(verdicts),
        "aggregation_rules_applied": rules,
        "per_advisor": {
            v.get("advisor", f"<verdict {i}>"): {
                "position": v.get("overall_position"),
                "confidence": v.get("confidence"),
            }
            for i, v in enumerate(verdicts)
        },
    }

    yaml.safe_dump(result, sys.stdout, default_flow_style=False, sort_keys=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
