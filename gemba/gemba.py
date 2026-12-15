#!/usr/bin/env python3
"""gemba: store a review in the KB and look for patterns across reviews.

    gemba.py save DRAFT.md            # write the note into the reviews folder
    gemba.py check DRAFT.md           # check the format only
    gemba.py due [--days 0]           # reviews whose re-check date has come (or comes within N days)
    gemba.py patterns [--min 3]       # counts per area, verdict, finding kind, person and team
    gemba.py patterns --person NAME   # all reviews that link one person (or --team NAME)

The reviews folder is $GEMBA_REVIEWS, default ~/knowledge-base/reviews. A review note has frontmatter
(see SKILL.md) and findings lines of the form
    - **kind** (document|number|impression): text
"""
import argparse
import datetime
import re
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

REVIEWS = Path(os.environ.get("GEMBA_REVIEWS", "~/knowledge-base/reviews")).expanduser()

KINDS = ["intent", "value", "joy", "frustration", "cost", "duplicate", "cause", "good", "improvement"]
VERDICTS = ["keep", "improve", "merge", "stop"]
FINDING_RE = re.compile(r"^- \*\*(\w+)\*\* \((document|number|impression)\): (.+)$")
WARNING = ("Careful: a pattern about people or teams invites confirmation bias, good or bad. "
           "Read the reviews that do not fit as well, and judge the next thing on its own.")


def frontmatter(text: str) -> dict:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    out = {}
    if not m:
        return out
    for line in m.group(1).splitlines():
        if ":" not in line or line.startswith(" "):
            continue
        k, v = line.split(":", 1)
        v = v.strip().strip('"')
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip().strip('"') for x in v[1:-1].split(",") if x.strip()]
        out[k.strip()] = v
    return out


def findings(text: str) -> list[tuple[str, str, str]]:
    return [m.groups() for m in (FINDING_RE.match(l) for l in text.splitlines()) if m]


def check(text: str) -> list[str]:
    fm, problems = frontmatter(text), []
    for k in ("title", "what", "area", "verdict", "confidence", "recheck"):
        if not fm.get(k):
            problems.append(f"frontmatter misses '{k}'")
    if fm.get("area") not in ("work", "personal"):
        problems.append("area must be work or personal")
    if fm.get("verdict") not in VERDICTS:
        problems.append(f"verdict must be one of {', '.join(VERDICTS)}")
    try:
        datetime.date.fromisoformat(fm.get("recheck", ""))
    except ValueError:
        problems.append("recheck must be a date, YYYY-MM-DD")
    fs = findings(text)
    if not fs:
        problems.append("no findings lines (- **kind** (document|number|impression): text)")
    for kind, _, _ in fs:
        if kind not in KINDS:
            problems.append(f"unknown finding kind '{kind}' (use {', '.join(KINDS)})")
    return problems


def slug(s: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", s.lower())).strip("-")[:60]


def save(draft: Path) -> None:
    text = draft.read_text(encoding="utf-8")
    problems = check(text)
    if problems:
        sys.exit("Not saved:\n- " + "\n- ".join(problems))
    fm = frontmatter(text)
    REVIEWS.mkdir(parents=True, exist_ok=True)
    note = REVIEWS / f"{datetime.date.today():%Y%m%d}_{slug(fm['what'])}.md"
    if note.exists():
        sys.exit(f"Not saved: {note} exists already; change 'what' or update that note")
    note.write_text(text, encoding="utf-8")
    print(f"Saved {note}\nRe-check: {fm['recheck']} (gemba.py due lists the ones that have come)")


def load_all() -> list[tuple[Path, dict, list]]:
    out = []
    for p in sorted(REVIEWS.glob("[0-9]*_*.md")):
        t = p.read_text(encoding="utf-8")
        out.append((p, frontmatter(t), findings(t)))
    return out


def as_list(v) -> list[str]:
    return v if isinstance(v, list) else ([v] if v else [])


def patterns(minimum: int, person: str | None, team: str | None) -> None:
    reviews = load_all()
    if not reviews:
        print("No reviews yet in", REVIEWS)
        return
    if person or team:
        key, name = ("people", person) if person else ("teams", team)
        hits = [r for r in reviews if name.lower() in [x.lower() for x in as_list(r[1].get(key))]]
        print(WARNING, "\n")
        print(f"{len(hits)} review(s) link {name}:")
        for p, fm, fs in hits:
            kinds = Counter(k for k, _, _ in fs)
            print(f"- {p.name}: {fm.get('verdict')}, confidence {fm.get('confidence')}; "
                  + ", ".join(f"{k} {n}" for k, n in kinds.most_common()))
        return
    print(f"{len(reviews)} review(s)\n")
    print("Verdicts:", dict(Counter(fm.get("verdict") for _, fm, _ in reviews)))
    by_area = defaultdict(Counter)
    for _, fm, fs in reviews:
        for k, _, _ in fs:
            by_area[fm.get("area")][k] += 1
    for area, c in by_area.items():
        print(f"Findings in {area}:", dict(c.most_common()))
    evidence = Counter(e for _, _, fs in reviews for _, e, _ in fs)
    print("Evidence:", dict(evidence), "(impressions are the weakest)")
    groups = []
    for key in ("people", "teams"):
        seen = defaultdict(list)
        for _, fm, fs in reviews:
            for n in as_list(fm.get(key)):
                seen[n].append((fm.get("verdict"), [k for k, _, _ in fs]))
        for n, rs in seen.items():
            if len(rs) >= minimum:
                verdicts = Counter(v for v, _ in rs)
                kinds = Counter(k for _, ks in rs for k in ks)
                groups.append(f"- {n} ({key}, {len(rs)} reviews): verdicts {dict(verdicts)}; findings {dict(kinds.most_common(4))}")
    if groups:
        print(f"\nPeople and teams with {minimum} or more reviews:")
        print("\n".join(groups))
        print("\n" + WARNING)
    else:
        print(f"\nNo person or team has {minimum} or more reviews yet: no pattern to report.")


def due(days: int) -> None:
    until = datetime.date.today() + datetime.timedelta(days=days)
    hits = []
    for p, fm, _ in load_all():
        try:
            when = datetime.date.fromisoformat(fm.get("recheck", ""))
        except ValueError:
            continue
        if when <= until:
            hits.append((when, p.name, fm.get("what"), fm.get("verdict")))
    if not hits:
        print("No re-checks due.")
    for when, name, what, verdict in sorted(hits):
        print(f"{when}: does '{verdict}' still hold for {what}? ({name})")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("save"); s.add_argument("draft", type=Path)
    c = sub.add_parser("check"); c.add_argument("draft", type=Path)
    d = sub.add_parser("due"); d.add_argument("--days", type=int, default=0)
    p = sub.add_parser("patterns"); p.add_argument("--min", type=int, default=3)
    p.add_argument("--person"); p.add_argument("--team")
    p.add_argument("--dir", type=Path, help="another reviews folder (for testing)")
    a = ap.parse_args()
    if a.cmd == "save":
        save(a.draft)
    elif a.cmd == "due":
        due(a.days)
    elif a.cmd == "check":
        problems = check(a.draft.read_text(encoding="utf-8"))
        print("OK" if not problems else "- " + "\n- ".join(problems))
    else:
        global REVIEWS
        if a.dir:
            REVIEWS = a.dir
        patterns(a.min, a.person, a.team)


if __name__ == "__main__":
    main()
