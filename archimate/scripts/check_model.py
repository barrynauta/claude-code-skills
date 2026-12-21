#!/usr/bin/env python3
"""Mechanical checks on an ArchiMate model in the Open Group Exchange Format (the XML that Archi
and most tools import and export).

Structure (errors):
  AM-X01  not well-formed XML, or not an exchange-format <model>
  AM-X02  an identifier used twice
  AM-E01  an element type that ArchiMate 3.x does not have
  AM-R01  a relationship type that ArchiMate 3.x does not have
  AM-R02  a relationship whose source or target is not in the model
  AM-V01  a view node that points to an element not in the model
  AM-V02  a view connection that points to a relationship not in the model
  AM-V03  a view connection whose ends do not show the relationship's source and target
  AM-E02  an element without a name (the exchange schema requires one; junctions excepted)

Metamodel (errors only where the rule is certain; everything else is left to the tool's own check):
  AM-R03  Specialization between two different types
  AM-R04  Flow or Triggering with a passive or motivation element at either end
  AM-R05  Access that does not run from behaviour or active structure to a passive element
  AM-R06  Assignment or Serving with a passive or motivation element at either end
  AM-J01  a junction that joins relationships of more than one type

Hygiene (warnings):
  AM-E03  an element on no view
  AM-V04  a node nested inside another node with no relationship between their elements (nesting
          without a relationship means nothing in the model; junctions excepted)

With --archi it also imports the file with Archi's command line (ARCHI, default
/Applications/Archi.app/Contents/MacOS/Archi). That proves the file is valid against the exchange
schema and loads. It does not check relationships: tested 21 Dec 2026, Archi's import accepted every
relationship that AM-R03 to AM-J01 flag. For the full relationship table, open the model in Archi
and run its Validator; this script does not copy the table.

Run:   python3 check_model.py model.xml [--archi] [--json]
Exit:  0 when there are no errors, 1 otherwise. Warnings never fail the check.
"""
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

XSI = "{http://www.w3.org/2001/XMLSchema-instance}type"
ARCHI = os.environ.get("ARCHI", "/Applications/Archi.app/Contents/MacOS/Archi")

ACTIVE = {"BusinessActor", "BusinessRole", "BusinessCollaboration", "BusinessInterface",
          "ApplicationComponent", "ApplicationCollaboration", "ApplicationInterface",
          "Node", "Device", "SystemSoftware", "TechnologyCollaboration", "TechnologyInterface",
          "Path", "CommunicationNetwork", "Equipment", "Facility", "DistributionNetwork"}
BEHAVIOUR = {f"{layer}{kind}" for layer in ("Business", "Application", "Technology")
             for kind in ("Process", "Function", "Interaction", "Event", "Service")}
PASSIVE = {"BusinessObject", "Contract", "Representation", "DataObject", "Artifact", "Material"}
MOTIVATION = {"Stakeholder", "Driver", "Assessment", "Goal", "Outcome", "Principle", "Requirement",
              "Constraint", "Meaning", "Value"}
STRATEGY = {"Resource", "Capability", "ValueStream", "CourseOfAction"}
IMPLEMENTATION = {"WorkPackage", "Deliverable", "ImplementationEvent", "Plateau", "Gap"}
OTHER = {"Product", "Grouping", "Location"}
JUNCTIONS = {"AndJunction", "OrJunction", "Junction"}
ELEMENT_TYPES = ACTIVE | BEHAVIOUR | PASSIVE | MOTIVATION | STRATEGY | IMPLEMENTATION | OTHER | JUNCTIONS
RELATIONSHIP_TYPES = {"Composition", "Aggregation", "Assignment", "Realization", "Serving", "Access",
                      "Influence", "Triggering", "Flow", "Specialization", "Association"}


def local(tag):
    return tag.split("}", 1)[-1]


def children(node, name):
    return [c for c in node if local(c.tag) == name]


def text_of(node, name):
    for c in children(node, name):
        if (c.text or "").strip():
            return c.text.strip()
    return ""


def check(path):
    out = []

    def add(code, level, where, msg):
        out.append({"code": code, "level": level, "id": where, "message": msg})

    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as e:
        add("AM-X01", "error", "", f"not well-formed XML: {e}")
        return out, {}
    if local(root.tag) != "model":
        add("AM-X01", "error", "", f"root element is <{local(root.tag)}>, not <model>")
        return out, {}

    seen = defaultdict(int)
    for n in root.iter():
        if n.get("identifier"):
            seen[n.get("identifier")] += 1
    for i, k in seen.items():
        if k > 1:
            add("AM-X02", "error", i, f"identifier used {k} times")

    elements, relationships = {}, {}
    for sec in children(root, "elements"):
        for e in children(sec, "element"):
            elements[e.get("identifier")] = (e.get(XSI), text_of(e, "name"))
    for sec in children(root, "relationships"):
        for r in children(sec, "relationship"):
            relationships[r.get("identifier")] = (r.get(XSI), r.get("source"), r.get("target"), r.get("accessType"))

    for i, (t, name) in elements.items():
        if t not in ELEMENT_TYPES:
            add("AM-E01", "error", i, f"unknown element type {t}")
        elif not name and t not in JUNCTIONS:
            add("AM-E02", "error", i, f"{t} without a name: the exchange schema requires one")

    def kind(i):
        return elements.get(i, relationships.get(i, (None,)))[0]

    junction_types = defaultdict(set)
    for i, (t, s, d, _acc) in relationships.items():
        if t not in RELATIONSHIP_TYPES:
            add("AM-R01", "error", i, f"unknown relationship type {t}")
            continue
        missing = [x for x in (s, d) if x not in elements and x not in relationships]
        if missing:
            add("AM-R02", "error", i, f"{t} points to {', '.join(map(str, missing))}, not in the model")
            continue
        ks, kd = kind(s), kind(d)
        for end in (s, d):
            if kind(end) in JUNCTIONS:
                junction_types[end].add(t)
        if ks in JUNCTIONS or kd in JUNCTIONS or s in relationships or d in relationships:
            continue
        if t == "Specialization" and ks != kd:
            add("AM-R03", "error", i, f"Specialization from {ks} to {kd}: only between elements of the same type")
        if t in ("Flow", "Triggering") and ({ks, kd} & (PASSIVE | MOTIVATION)):
            add("AM-R04", "error", i, f"{t} from {ks} to {kd}: passive and motivation elements do not take part in flows")
        if t == "Access" and not ((ks in BEHAVIOUR | ACTIVE) and kd in PASSIVE):
            add("AM-R05", "error", i, f"Access from {ks} to {kd}: runs from behaviour or active structure to a passive element")
        if t in ("Assignment", "Serving") and ({ks, kd} & (PASSIVE | MOTIVATION)):
            add("AM-R06", "error", i, f"{t} from {ks} to {kd}: not with a passive or motivation element")
    for j, ts in junction_types.items():
        if len(ts) > 1:
            add("AM-J01", "error", j, f"junction joins {', '.join(sorted(ts))}: one relationship type per junction")

    on_view = set()
    pairs = set()
    for i, (t, s, d, _acc) in relationships.items():
        pairs.add((s, d))
        pairs.add((d, s))
    for views in children(root, "views"):
        for diagrams in children(views, "diagrams"):
            for v in children(diagrams, "view"):
                vname = text_of(v, "name") or v.get("identifier")
                node_el = {}

                def walk(parent, outer):
                    for n in children(parent, "node"):
                        ref = n.get("elementRef")
                        if ref:
                            node_el[n.get("identifier")] = ref
                            on_view.add(ref)
                            if ref not in elements:
                                add("AM-V01", "error", n.get("identifier"), f"node on view '{vname}' points to {ref}, not in the model")
                            elif (outer and outer in elements and (outer, ref) not in pairs
                                  and elements[ref][0] not in JUNCTIONS and elements[outer][0] not in JUNCTIONS):
                                add("AM-V04", "warning", n.get("identifier"),
                                    f"on view '{vname}', {elements[ref][1] or ref} is nested in {elements[outer][1] or outer} with no relationship between them")
                        walk(n, ref or outer)

                walk(v, None)
                for c in children(v, "connection"):
                    ref = c.get("relationshipRef")
                    if not ref:
                        continue
                    if ref not in relationships:
                        add("AM-V02", "error", c.get("identifier"), f"connection on view '{vname}' points to {ref}, not in the model")
                        continue
                    _t, s, d, _acc = relationships[ref]
                    a, b = node_el.get(c.get("source")), node_el.get(c.get("target"))
                    if a is not None and b is not None and (a, b) != (s, d):
                        add("AM-V03", "error", c.get("identifier"),
                            f"connection on view '{vname}' draws {ref} between other elements than its source and target")
    for i, (t, name) in elements.items():
        if i not in on_view and t not in JUNCTIONS:
            add("AM-E03", "warning", i, f"{t} '{name or i}' is on no view")

    stats = {"elements": len(elements), "relationships": len(relationships), "on_views": len(on_view)}
    return out, stats


def archi_import(path):
    """Import with Archi's command line: proves the file is schema-valid and loads (not that relationships are allowed)."""
    if not Path(ARCHI).exists():
        return None, f"Archi not found at {ARCHI}: import not tried"
    with tempfile.TemporaryDirectory() as t:
        saved = Path(t) / "check.archimate"
        r = subprocess.run([ARCHI, "-application", "com.archimatetool.commandline.app", "-consoleLog", "-nosplash",
                            "-data", t, "--xmlexchange.import", str(Path(path).resolve()), "--saveModel", str(saved)],
                           capture_output=True, text=True, timeout=300)
        if r.returncode == 0 and saved.exists():
            return True, "Archi imported the model"
        lines = [x.strip() for x in (r.stdout + "\n" + r.stderr).splitlines()
                 if x.strip() and not x.strip().startswith(("at ", "...", "WARNING:")) and "[XML Exchange]" not in x]
        return False, "Archi refused the model: " + " | ".join(lines[:3])


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 2
    path = Path(args[0])
    findings, stats = check(path)
    archi = None
    if "--archi" in argv:
        ok, msg = archi_import(path)
        archi = {"ok": ok, "message": msg}
        if ok is False:
            findings.append({"code": "AM-A01", "level": "error", "id": "", "message": msg})
    errors = [f for f in findings if f["level"] == "error"]
    if "--json" in argv:
        print(json.dumps({"file": str(path), "stats": stats, "archi": archi, "findings": findings}, indent=2))
    else:
        print(f"{path}: {stats.get('elements', 0)} elements, {stats.get('relationships', 0)} relationships, "
              f"{len(errors)} errors, {len(findings) - len(errors)} warnings")
        for f in findings:
            print(f"  {f['level']:7} {f['code']}  {f['id']}  {f['message']}")
        if archi and archi["ok"] is not False:
            print(f"  {archi['message']}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
