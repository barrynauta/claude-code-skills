#!/usr/bin/env python3
"""validate_pre_pass.py: validate the Phase 1.5 pre-pass output against the roster.

The pre-pass is one YAML document:

    mode: tactical | strategic | operational
    sub_mode: repo | pr | null
    summary: {sections: [...], claims: [...], vocabulary: [...], cited_frameworks: [...],
              explicit_nfrs: [...], scope: "..."}
    routing:            # conditional advisors of this mode only (helpers/roster.py)
      "Delivery Realist": {run: true, justification: "..."}
    excerpts:           # lane excerpts per advisor that may run
      "Solution Architect": |
        Section 4.2: ...

Rules: routing covers every conditional advisor of the mode and no always-run one;
every routing entry has a boolean run and a non-empty justification; excerpts exist
for every always-run advisor, every advisor routed run: true and, in tactical mode,
every expansion-eligible advisor (so Phase 3.5 needs no second pre-pass).

    cat pre_pass.yaml | python3 validate_pre_pass.py      # exit 0 valid, 1 invalid, 2 bad input
"""
from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("ERROR: pyyaml not installed (pip install pyyaml)\n")
    sys.exit(2)

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import ALWAYS, CONDITIONAL, canonical, mode_key  # noqa: E402


def validate(doc: dict) -> tuple[list[str], int, str]:
    e: list[str] = []
    mode = doc.get("mode")
    if mode not in ("tactical", "strategic", "operational"):
        return [f"mode {mode!r} must be tactical, strategic or operational"], 0, ""
    key = mode_key(mode, doc.get("sub_mode"))
    always, cond = set(ALWAYS[key]), set(CONDITIONAL[key]) - set(ALWAYS[key])
    if not isinstance(doc.get("summary"), dict):
        e.append("summary must be a mapping")
    elif not str(doc["summary"].get("scope", "")).strip():
        e.append("summary.scope must state the declared scope boundary")
    routing = {canonical(k): v for k, v in (doc.get("routing") or {}).items()}
    excerpts = {canonical(k): v for k, v in (doc.get("excerpts") or {}).items()}
    if key == "tactical":
        if routing:
            e.append("tactical mode has no routing (Phase 3.5 asks the user); leave routing empty")
    else:
        missing = cond - set(routing)
        if missing:
            e.append(f"routing misses conditional advisors: {sorted(missing)}")
        if always & set(routing):
            e.append(f"routing must not include always-run advisors: {sorted(always & set(routing))}")
        unknown = set(routing) - cond - always
        if unknown:
            e.append(f"routing has advisors not eligible in {key}: {sorted(unknown)}")
        for a, r in routing.items():
            if not isinstance(r, dict) or not isinstance(r.get("run"), bool):
                e.append(f"routing[{a!r}] needs a boolean 'run'")
            elif not str(r.get("justification", "")).strip():
                e.append(f"routing[{a!r}] needs a non-empty justification")
    selected = {a for a, r in routing.items() if isinstance(r, dict) and r.get("run") is True}
    need = always | selected | (cond if key == "tactical" else set())
    if need - set(excerpts):
        e.append(f"excerpts missing for: {sorted(need - set(excerpts))}")
    for a, x in excerpts.items():
        if not isinstance(x, str):
            e.append(f"excerpts[{a!r}] must be a string")
    return e, len(selected), key


def main() -> int:
    text = sys.stdin.read()
    if not text.strip():
        sys.stderr.write("ERROR: no input on stdin\n")
        return 2
    try:
        doc = yaml.safe_load(text)
    except yaml.YAMLError as ex:
        sys.stderr.write(f"ERROR: malformed YAML: {ex}\n")
        return 2
    if not isinstance(doc, dict):
        sys.stderr.write("ERROR: top-level YAML must be a mapping\n")
        return 2
    errors, n, key = validate(doc)
    if errors:
        sys.stderr.write("PRE-PASS INVALID:\n")
        sys.stderr.writelines(f"  - {x}\n" for x in errors)
        return 1
    print(f"OK: pre-pass valid for {key}; {n} conditional advisor(s) routed to run")
    if key != "tactical" and n == 0:
        print("WARNING: no conditional advisor selected. Failsafe: run every advisor eligible for this mode.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
