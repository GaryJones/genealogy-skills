#!/usr/bin/env python3
"""Command-line reports over a GEDCOM file (or Ancestry's .zip export).

    python3 ged.py FILE info
    python3 ged.py FILE find "Mary Ann"
    python3 ged.py FILE person <pid|xref|name> [--sources]
    python3 ged.py FILE descendants <pid> [--depth N] [--skip NAME ...]
    python3 ged.py FILE ancestors <pid> [--depth N]
    python3 ged.py FILE family <pid>                # parents, siblings, spouses, children
    python3 ged.py FILE no-death [--born-before 1926] [--root PID]
    python3 ged.py FILE living-check [--age 105]    # no death, but born too long ago
    python3 ged.py FILE unsourced [--born-before 1926] [--facts]
    python3 ged.py FILE no-description              # facts with a source but no description
    python3 ged.py FILE sex-unknown
    python3 ged.py FILE duplicates
    python3 ged.py FILE records <pid>               # Ancestry records cited (collection:record)
    python3 ged.py FILE who-cites <collection:record | record>
    python3 ged.py FILE collections                 # citation counts per Ancestry collection
    python3 ged.py FILE places <text>               # people with any fact at a place

Add --links to print Ancestry person URLs (needs the tree id from the file,
or pass --tree ID; --domain defaults to www.ancestry.co.uk).
Output is plain text, one line per person, to keep it cheap to read.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gedcom import load, Person  # noqa: E402

# A few common Ancestry collection ids (UK-focused). Unknown ids print as numbers.
COLLECTIONS = {
    "8912": "E&W births 1837-1915", "8782": "E&W births 1916-2007",
    "8913": "E&W marriages 1837-1915", "8753": "E&W marriages 1916-2005",
    "8914": "E&W deaths 1837-1915", "7579": "E&W deaths 1916-2007",
    "60630": "E&W deaths 1989-2025", "61596": "1939 Register", "63150": "1921 census",
    "2352": "1911 census", "7814": "1901 census", "6598": "1891 census",
    "7572": "1881 census", "8767": "1861 census",
    "8860": "1851 census", "8978": "1841 census", "1904": "Probate calendar 1858-1995",
    "9841": "Select births & christenings", "9852": "Select marriages",
    
    "1219": "WWI service records", "1262": "WWI medal cards", "1543": "Soldiers Died",
    "2997": "UK outward passenger lists",
}


def coll_name(g, coll):
    """Name a collection from the export's own source titles, else the table above."""
    if not hasattr(g, "_colls"):
        seen = defaultdict(Counter)
        for p in g.people.values():
            for c in p.citations:
                if c.apid and c.source:
                    seen[c.collection][g.source_title(c.source)] += 1
        g._colls = {k: v.most_common(1)[0][0] for k, v in seen.items() if v}
    return g._colls.get(coll) or COLLECTIONS.get(coll, "")


def out(line=""):
    print(line)


def url(g, p, args):
    tree = args.tree or g.tree_id
    if not (args.links and tree):
        return ""
    return f"  https://{args.domain}/family-tree/person/tree/{tree}/person/{p.pid}/facts"


def show(g, p, args, indent=""):
    out(f"{indent}{p.label()}{url(g, p, args)}")


def need(g, key):
    p = g.person(key)
    if not p:
        hits = g.find(key)
        if hits:
            out(f"Ambiguous '{key}'. Matches:")
            for h in hits[:30]:
                out(f"  {h.label()}")
        else:
            out(f"No person matches '{key}'.")
        sys.exit(1)
    return p


def describe_event(e):
    s = f"{e.label}: {e.short() or e.value}"
    if e.note:
        s += f" — {e.note.replace(chr(10), ' ')[:160]}"
    if e.citations:
        s += f"  [{len(e.citations)} src]"
    return s


# ---- commands -----------------------------------------------------------

def cmd_info(g, args):
    out(f"GEDCOM {g.version}; tree {g.tree_name!r} id {g.tree_id}; exported {g.export_date}")
    n_apid = sum(1 for p in g.people.values() for c in p.citations if c.apid)
    out(f"{len(g.people)} people, {len(g.families)} families, {len(g.sources)} sources, "
        f"{n_apid} citations with Ancestry record ids")


def cmd_find(g, args):
    for p in sorted(g.find(args.text), key=lambda p: (p.birth_year or 0)):
        show(g, p, args)


def cmd_person(g, args):
    p = need(g, args.key)
    show(g, p, args)
    out(f"  sex {p.sex or '?'}; xref {p.xref}")
    for a in p.alt_names:
        out(f"  also: {a}")
    for e in p.events:
        out("  " + describe_event(e))
        if args.sources:
            for c in e.citations:
                coll = coll_name(g, c.collection) or c.collection
                rec = f" ({coll}:{c.record})" if c.apid else ""
                out(f"      · {g.source_title(c.source)[:60]}{rec} {c.page[:100]}")
    for par in g.parents(p):
        out(f"  parent: {par.label()}")
    for fam in g.spouse_families(p):
        sp = [g.people[x] for x in fam.spouses() if x != p.xref and x in g.people]
        m = next((e for e in fam.events if e.tag == "MARR"), None)
        out(f"  spouse: {sp[0].label() if sp else '(none)'}"
            + (f" — married {m.short()}" if m else ""))
        for c in fam.children:
            if c in g.people:
                out(f"    child: {g.people[c].label()}")


def cmd_family(g, args):
    p = need(g, args.key)
    show(g, p, args)
    for x in g.parents(p):
        show(g, x, args, "  parent  ")
    for x in g.siblings(p):
        show(g, x, args, "  sibling ")
    for x in g.spouses(p):
        show(g, x, args, "  spouse  ")
    for x in g.children(p):
        show(g, x, args, "  child   ")


def cmd_descendants(g, args):
    root = need(g, args.key)
    skip = [s.lower() for s in (args.skip or [])]
    seen = set()

    def walk(p: Person, depth, indent):
        if p.xref in seen:
            out(f"{indent}{p.label()} (already shown)")
            return
        seen.add(p.xref)
        show(g, p, args, indent)
        for fam in g.spouse_families(p):
            sp = [g.people[x] for x in fam.spouses() if x != p.xref and x in g.people]
            m = next((e for e in fam.events if e.tag == "MARR"), None)
            if sp or m:
                out(f"{indent}  = {sp[0].label() if sp else '(unknown)'}"
                    + (f"  m. {m.short()}" if m else ""))
            if depth >= args.depth:
                continue
            for cx in fam.children:
                c = g.people.get(cx)
                if c and not any(s in c.name.lower() for s in skip):
                    walk(c, depth + 1, indent + "    ")

    walk(root, 0, "")


def cmd_ancestors(g, args):
    root = need(g, args.key)

    def walk(p, depth, label):
        show(g, p, args, "  " * depth + label)
        if depth >= args.depth:
            return
        for par in g.parents(p):
            walk(par, depth + 1, "F: " if par.sex == "M" else "M: ")

    walk(root, 0, "")


def in_scope(g, args):
    """People reachable from --root (ancestors, descendants and their spouses), or everyone."""
    if not getattr(args, "root", None):
        return list(g.people.values())
    root = need(g, args.root)
    keep, todo = set(), [root]
    while todo:
        p = todo.pop()
        if p.xref in keep:
            continue
        keep.add(p.xref)
        todo += g.parents(p) + g.children(p) + g.spouses(p)
    return [g.people[x] for x in keep]


def cmd_no_death(g, args):
    rows = [p for p in in_scope(g, args) if not p.death and p.birth_year
            and p.birth_year < args.born_before]
    for p in sorted(rows, key=lambda p: p.birth_year):
        show(g, p, args)
    out(f"{len(rows)} people born before {args.born_before} with no death or burial")


def cmd_living_check(g, args):
    year = dt.date.today().year
    rows = []
    for p in g.people.values():
        if p.death or not p.birth_year:
            continue
        if year - p.birth_year >= args.age:
            rows.append(p)
    for p in sorted(rows, key=lambda p: p.birth_year):
        show(g, p, args)
    out(f"{len(rows)} people with no death recorded who would be {args.age}+ now "
        "(Ancestry may still show them as Living)")


def cmd_unsourced(g, args):
    rows = []
    for p in in_scope(g, args):
        if args.born_before and (not p.birth_year or p.birth_year >= args.born_before):
            continue
        if args.facts:
            bad = [e for e in p.events if not e.citations]
            if bad:
                rows.append((p, ", ".join(f"{e.label} {e.year or ''}".strip() for e in bad)))
        elif not p.citations:
            rows.append((p, ""))
    for p, extra in sorted(rows, key=lambda r: r[0].birth_year or 9999):
        out(f"{p.label()}{(' — ' + extra) if extra else ''}{url(g, p, args)}")
    out(f"{len(rows)} people" + (" with unsourced facts" if args.facts else " with no sources"))


def cmd_no_description(g, args):
    n = 0
    for p in g.people.values():
        bad = [e for e in p.events if e.citations and not e.note]
        if bad:
            n += 1
            out(f"{p.label()} — " + ", ".join(sorted({f'{e.label} {e.year or ""}'.strip() for e in bad})))
    out(f"{n} people have sourced facts with no description")


def cmd_sex_unknown(g, args):
    rows = [p for p in g.people.values() if p.sex not in ("M", "F")]
    for p in rows:
        show(g, p, args)
    out(f"{len(rows)} people with sex not M/F")


def norm(s):
    return re.sub(r"[^a-z ]", "", s.lower()).strip()


def cmd_duplicates(g, args):
    groups = defaultdict(list)
    for p in g.people.values():
        first = norm(p.given).split(" ")[0] if p.given else norm(p.name).split(" ")[0] if p.name else ""
        key = (first, norm(p.surname))
        if first and key[1]:
            groups[key].append(p)
    n = 0
    for key, ps in groups.items():
        if len(ps) < 2:
            continue
        ps.sort(key=lambda p: p.birth_year or 0)
        for i, a in enumerate(ps):
            for b in ps[i + 1:]:
                ya, yb = a.birth_year, b.birth_year
                if ya and yb and abs(ya - yb) > 2:
                    continue
                pa = {x.xref for x in g.parents(a)}
                pb = {x.xref for x in g.parents(b)}
                why = "same parents" if pa and pa == pb else ("years match" if ya and yb else "name only")
                if why == "name only" and not args.loose:
                    continue
                n += 1
                out(f"{a.label()}  <>  {b.label()}  ({why})")
    out(f"{n} possible duplicate pairs" + ("" if args.loose else " (use --loose to include name-only matches)"))


def cmd_records(g, args):
    p = need(g, args.key)
    show(g, p, args)
    seen = set()
    for e in [None] + p.events:
        cits = p.citations if e is None else e.citations
        for c in cits:
            if not c.apid or (c.apid, e and e.tag) in seen:
                continue
            seen.add((c.apid, e and e.tag))
            if e is None:
                continue
            coll = coll_name(g, c.collection)
            out(f"  {e.label:<12} {c.collection}:{c.record}  {coll}  {c.page[:80]}")
    loose, done = [], {c.apid for e in p.events for c in e.citations}
    for c in p.citations:
        if c.apid and c.apid not in done:
            done.add(c.apid)
            loose.append(c)
    for fam in g.spouse_families(p):
        for e in fam.events:
            for c in e.citations:
                if c.apid and c.apid not in done:
                    done.add(c.apid)
                    out(f"  {e.label:<12} {c.collection}:{c.record}  {coll_name(g, c.collection)}")
    for c in loose:
        out(f"  {'(name/person)':<12} {c.collection}:{c.record}  {coll_name(g, c.collection)}")


def cmd_who_cites(g, args):
    want = args.record
    for p in g.people.values():
        for c in p.citations:
            if c.apid and (want == c.record or want == f"{c.collection}:{c.record}"):
                show(g, p, args)
                break


def cmd_collections(g, args):
    cnt = Counter(c.collection for p in g.people.values() for c in p.citations if c.apid)
    for coll, n in cnt.most_common():
        out(f"{n:6}  {coll:>6}  {coll_name(g, coll)[:70]}")


def cmd_places(g, args):
    t = args.text.lower()
    for p in g.people.values():
        hits = [e for e in p.events if t in (e.place or "").lower()]
        if hits:
            out(f"{p.label()} — " + "; ".join(f"{e.label} {e.year or ''}".strip() for e in hits)
                + url(g, p, args))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--links", action="store_true", help="append Ancestry person URLs")
    ap.add_argument("--tree", help="Ancestry tree id (default: from the file header)")
    ap.add_argument("--domain", default="www.ancestry.co.uk")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("info")
    s = sub.add_parser("find"); s.add_argument("text")
    s = sub.add_parser("person"); s.add_argument("key"); s.add_argument("--sources", action="store_true")
    s = sub.add_parser("family"); s.add_argument("key")
    s = sub.add_parser("descendants"); s.add_argument("key"); s.add_argument("--depth", type=int, default=99)
    s.add_argument("--skip", nargs="*", help="first names of children whose lines to leave out")
    s = sub.add_parser("ancestors"); s.add_argument("key"); s.add_argument("--depth", type=int, default=6)
    s = sub.add_parser("no-death"); s.add_argument("--born-before", type=int, default=1926); s.add_argument("--root")
    s = sub.add_parser("living-check"); s.add_argument("--age", type=int, default=105)
    s = sub.add_parser("unsourced"); s.add_argument("--born-before", type=int); s.add_argument("--facts", action="store_true")
    s.add_argument("--root")
    sub.add_parser("no-description")
    sub.add_parser("sex-unknown")
    s = sub.add_parser("duplicates"); s.add_argument("--loose", action="store_true")
    s = sub.add_parser("records"); s.add_argument("key")
    s = sub.add_parser("who-cites"); s.add_argument("record")
    sub.add_parser("collections")
    s = sub.add_parser("places"); s.add_argument("text")

    args = ap.parse_args()
    g = load(args.file)
    globals()["cmd_" + args.cmd.replace("-", "_")](g, args)


if __name__ == "__main__":
    main()
