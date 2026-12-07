#!/usr/bin/env python3
"""validate_verdict.py: validate one advisor verdict against the schema in SKILL.md.

Reads YAML from stdin. Exit 0 valid, 1 invalid (errors on stderr), 2 bad input.

    cat verdict.yaml | python3 validate_verdict.py
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: pyyaml not installed (pip install pyyaml)\n")
    sys.exit(2)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import ADVISORS, MATURITY, canonical, mode_key  # noqa: E402

VALID_MODE = {"tactical", "strategic", "operational"}
VALID_SUB_MODE = {"repo", "pr", None}
VALID_CONFIDENCE = {"early-signal", "provisional", "substantive", "high", "decisive"}
VALID_POSITION = {"accept", "accept-with-conditions", "reject", "reject-and-rework", "insufficient-information"}
VALID_SEVERITY = {"low", "medium", "high", "critical"}
REQUIRED_LISTS = ["key_findings", "risks", "recommendations", "unresolved_questions",
                  "standing_instructions_applied"]


def norm_sub(v):
    """Accept a bare null, the string "null" or an empty value for no sub-mode."""
    if v is None or str(v).strip().lower() in ("", "null", "none"):
        return None
    return str(v).strip().lower()


def validate(v: dict[str, Any]) -> list[str]:
    e: list[str] = []
    adv = canonical(v.get("advisor", ""))
    if not adv:
        e.append("missing required field 'advisor'")
    elif adv not in ADVISORS:
        e.append(f"advisor {adv!r} is not in the roster (helpers/roster.py)")
    if not isinstance(v.get("artefact_id"), str) or not v["artefact_id"].strip():
        e.append("artefact_id must be a non-empty string")
    mode = v.get("mode")
    if mode not in VALID_MODE:
        e.append(f"mode {mode!r} not in {sorted(VALID_MODE)}")
    if "sub_mode" not in v:
        e.append("missing required field 'sub_mode' (null outside operational mode)")
    sub = norm_sub(v.get("sub_mode"))
    if sub not in VALID_SUB_MODE:
        e.append(f"sub_mode {v.get('sub_mode')!r} must be repo, pr or null")
    if mode == "operational" and sub is None:
        e.append("operational verdicts need sub_mode repo or pr")
    if mode in VALID_MODE:
        scale = MATURITY[mode_key(mode, sub)]
        if v.get("maturity") not in scale:
            e.append(f"maturity {v.get('maturity')!r} not in {scale} for this mode")
    if v.get("confidence") not in VALID_CONFIDENCE:
        e.append(f"confidence {v.get('confidence')!r} not in {sorted(VALID_CONFIDENCE)}")
    if v.get("overall_position") not in VALID_POSITION:
        e.append(f"overall_position {v.get('overall_position')!r} not in {sorted(VALID_POSITION)}")
    for f in REQUIRED_LISTS:
        if f not in v:
            e.append(f"missing required field {f!r} (use [] if empty)")
        elif not isinstance(v[f], list):
            e.append(f"field {f!r} must be a list (use [] if empty)")
    for i, r in enumerate(v.get("risks") or []):
        if not isinstance(r, dict):
            e.append(f"risks[{i}] must be a mapping")
            continue
        for k in ("description", "severity", "rationale"):
            if k not in r:
                e.append(f"risks[{i}]: missing {k!r}")
        if r.get("severity") not in VALID_SEVERITY:
            e.append(f"risks[{i}]: severity {r.get('severity')!r} not in {sorted(VALID_SEVERITY)}")
    return e


def main() -> int:
    text = sys.stdin.read()
    if not text.strip():
        sys.stderr.write("ERROR: no input on stdin\n")
        return 2
    try:
        v = yaml.safe_load(text)
    except yaml.YAMLError as ex:
        sys.stderr.write(f"ERROR: malformed YAML (look for a duplicate key or stray fence): {ex}\n")
        return 2
    if not isinstance(v, dict):
        sys.stderr.write("ERROR: top-level YAML must be a mapping\n")
        return 2
    errors = validate(v)
    if errors:
        sys.stderr.write(f"VALIDATION FAILED for {v.get('advisor', '<unknown advisor>')}:\n")
        sys.stderr.writelines(f"  - {x}\n" for x in errors)
        return 1
    print(f"OK: {canonical(v['advisor'])} verdict on {v['artefact_id']} is valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
