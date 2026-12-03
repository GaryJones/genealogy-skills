#!/usr/bin/env python3
"""Small, dependency-free GEDCOM 5.5.1 reader, tuned for Ancestry.com exports.

Usage as a library:
    from gedcom import load
    g = load("tree.ged")          # or a .zip straight from Ancestry
    p = g.people["@I_512345678@"]
    print(p.name, p.birth, p.death)

Ancestry specifics handled here:
  * person ids like @I_512345678@ map to Ancestry person ids (pids) like -512345678,
    and @I112000000101@ maps to 112000000101 (see Person.pid);
  * citations carry `_APID 1,<collectionId>::<recordId>`, which identifies the
    Ancestry record behind a fact (see Citation.collection / Citation.record);
  * the tree id is in HEAD > SOUR > _TREE > RIN.
"""
from __future__ import annotations

import io
import re
import sys
import zipfile
from dataclasses import dataclass, field

LINE = re.compile(r"^\s*(\d+)\s+(?:(@[^@]+@)\s+)?(\S+)(?:\s(.*))?$")

EVENT_TAGS = {
    "BIRT": "Birth", "CHR": "Christening", "BAPM": "Baptism", "DEAT": "Death",
    "BURI": "Burial", "CREM": "Cremation", "RESI": "Residence", "CENS": "Census",
    "OCCU": "Occupation", "EDUC": "Education", "EMIG": "Emigration",
    "IMMI": "Immigration", "NATU": "Naturalisation", "PROB": "Probate",
    "WILL": "Will", "MARR": "Marriage", "DIV": "Divorce", "MARB": "Banns",
    "MARL": "Marriage licence", "ENGA": "Engagement", "EVEN": "Event",
    "_MILT": "Military", "RELI": "Religion", "TITL": "Title", "ARVL": "Arrival",
    "DPRT": "Departure",
}

YEAR = re.compile(r"(1[5-9]\d\d|20\d\d)")


class Node:
    __slots__ = ("level", "xref", "tag", "value", "children", "parent")

    def __init__(self, level, xref, tag, value, parent=None):
        self.level, self.xref, self.tag, self.value = level, xref, tag, value or ""
        self.children: list[Node] = []
        self.parent = parent

    def first(self, *path):
        node = self
        for tag in path:
            node = next((c for c in node.children if c.tag == tag), None)
            if node is None:
                return None
        return node

    def val(self, *path, default=""):
        n = self.first(*path)
        return n.value if n is not None else default

    def all(self, tag):
        return [c for c in self.children if c.tag == tag]

    def __repr__(self):
        return f"<{self.level} {self.xref or ''} {self.tag} {self.value[:40]!r}>"


@dataclass
class Citation:
    source: str          # @S...@ pointer, or "" for inline sources
    page: str
    apid: str            # raw "_APID" value, e.g. "1,8753::87654321"
    note: str = ""

    @property
    def collection(self):
        m = re.match(r"\d+,(\d+)::(\d+)", self.apid or "")
        return m.group(1) if m else ""

    @property
    def record(self):
        m = re.match(r"\d+,(\d+)::(\d+)", self.apid or "")
        return m.group(2) if m else ""


@dataclass
class Event:
    tag: str
    date: str = ""
    place: str = ""
    note: str = ""          # Ancestry stores the fact "description" here
    value: str = ""
    citations: list = field(default_factory=list)

    @property
    def label(self):
        return EVENT_TAGS.get(self.tag, self.tag)

    @property
    def year(self):
        m = YEAR.search(self.date or "")
        return int(m.group(1)) if m else None

    def short(self):
        bits = [b for b in (self.date, self.place) if b]
        return " • ".join(bits)


@dataclass
class Person:
    xref: str
    name: str = ""
    given: str = ""
    surname: str = ""
    alt_names: list = field(default_factory=list)
    sex: str = ""
    events: list = field(default_factory=list)
    famc: list = field(default_factory=list)
    fams: list = field(default_factory=list)
    citations: list = field(default_factory=list)   # all citations, any level
    notes: list = field(default_factory=list)
    node: Node | None = None

    @property
    def pid(self):
        core = self.xref.strip("@")
        core = core[1:] if core.startswith("I") else core
        return "-" + core[1:] if core.startswith("_") else core

    def event(self, tag):
        return next((e for e in self.events if e.tag == tag), None)

    @property
    def birth(self):
        return self.event("BIRT") or self.event("CHR") or self.event("BAPM")

    @property
    def death(self):
        return self.event("DEAT") or self.event("BURI") or self.event("CREM")

    @property
    def birth_year(self):
        b = self.birth
        return b.year if b else None

    @property
    def death_year(self):
        d = self.death
        return d.year if d else None

    def lifespan(self):
        b, d = self.birth_year, self.death_year
        return f"{b or '?'}–{d or ''}"

    def label(self):
        return f"{self.name or '(no name)'} ({self.lifespan()}) [{self.pid}]"


@dataclass
class Family:
    xref: str
    husb: str = ""
    wife: str = ""
    children: list = field(default_factory=list)
    events: list = field(default_factory=list)

    def spouses(self):
        return [x for x in (self.husb, self.wife) if x]


class Gedcom:
    def __init__(self, roots):
        self.roots = roots
        self.people: dict[str, Person] = {}
        self.families: dict[str, Family] = {}
        self.sources: dict[str, Node] = {}
        self.head = next((r for r in roots if r.tag == "HEAD"), None)
        for r in roots:
            if r.tag == "INDI":
                self.people[r.xref] = _person(r)
            elif r.tag == "FAM":
                self.families[r.xref] = _family(r)
            elif r.tag == "SOUR":
                self.sources[r.xref] = r
        self._by_pid = {p.pid: p for p in self.people.values()}

    # ---- header -------------------------------------------------------
    @property
    def version(self):
        return self.head.val("GEDC", "VERS") if self.head else ""

    @property
    def tree_id(self):
        return self.head.val("SOUR", "_TREE", "RIN") if self.head else ""

    @property
    def tree_name(self):
        return self.head.val("SOUR", "_TREE") if self.head else ""

    @property
    def export_date(self):
        return self.head.val("DATE") if self.head else ""

    # ---- lookup -------------------------------------------------------
    def person(self, key: str) -> Person | None:
        """Find by xref (@I..@), Ancestry pid (-512345678 / 1120000001), or name."""
        key = key.strip()
        if key in self.people:
            return self.people[key]
        if key in self._by_pid:
            return self._by_pid[key]
        hits = self.find(key)
        return hits[0] if len(hits) == 1 else None

    def find(self, text: str):
        t = text.lower()
        return [p for p in self.people.values()
                if t in p.name.lower() or any(t in a.lower() for a in p.alt_names)]

    def source_title(self, xref):
        n = self.sources.get(xref)
        return n.val("TITL") if n is not None else ""

    # ---- relationships ------------------------------------------------
    def parents(self, p: Person):
        out = []
        for f in p.famc:
            fam = self.families.get(f)
            if fam:
                out += [self.people[x] for x in fam.spouses() if x in self.people]
        return out

    def spouse_families(self, p: Person):
        return [self.families[f] for f in p.fams if f in self.families]

    def spouses(self, p: Person):
        out = []
        for fam in self.spouse_families(p):
            out += [self.people[x] for x in fam.spouses() if x != p.xref and x in self.people]
        return out

    def children(self, p: Person):
        out = []
        for fam in self.spouse_families(p):
            out += [self.people[c] for c in fam.children if c in self.people]
        return out

    def siblings(self, p: Person):
        out = []
        for f in p.famc:
            fam = self.families.get(f)
            if fam:
                out += [self.people[c] for c in fam.children if c != p.xref and c in self.people]
        return out


# ---------------------------------------------------------------------------

def _read_text(path: str) -> str:
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.lower().endswith(".ged")]
            if not names:
                sys.exit(f"No .ged file inside {path}")
            raw = z.read(names[0])
    else:
        with open(path, "rb") as f:
            raw = f.read()
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1", "replace")


def parse(text: str):
    roots, stack = [], []
    for raw in io.StringIO(text):
        line = raw.rstrip("\r\n")
        if not line.strip():
            continue
        m = LINE.match(line)
        if not m:
            continue
        level, xref, tag, value = int(m.group(1)), m.group(2), m.group(3), m.group(4) or ""
        if tag in ("CONC", "CONT") and stack:
            # continuation lines extend the value of their parent (one level up)
            while stack and stack[-1].level >= level:
                stack.pop()
            if stack:
                stack[-1].value += ("\n" if tag == "CONT" else "") + value
            continue
        while stack and stack[-1].level >= level:
            stack.pop()
        parent = stack[-1] if stack else None
        node = Node(level, xref, tag, value, parent)
        (parent.children if parent else roots).append(node)
        stack.append(node)
    return roots


def load(path: str) -> Gedcom:
    return Gedcom(parse(_read_text(path)))


def _citations(node: Node):
    out = []
    for s in node.all("SOUR"):
        out.append(Citation(
            source=s.value if s.value.startswith("@") else "",
            page=s.val("PAGE"),
            apid=s.val("_APID"),
            note=s.val("NOTE") or s.val("DATA", "TEXT"),
        ))
    return out


def _event(n: Node) -> Event:
    return Event(tag=n.tag, date=n.val("DATE"), place=n.val("PLAC"),
                 note=n.val("NOTE"), value=n.value, citations=_citations(n))


def _person(r: Node) -> Person:
    p = Person(xref=r.xref, node=r)
    names = r.all("NAME")
    if names:
        first = names[0]
        p.name = first.value.replace("/", "").strip()
        p.name = re.sub(r"\s+", " ", p.name)
        p.given = first.val("GIVN")
        p.surname = first.val("SURN") or (re.search(r"/([^/]*)/", first.value) or [None, ""])[1]
        p.alt_names = [re.sub(r"\s+", " ", n.value.replace("/", "")).strip() for n in names[1:]]
        p.citations += [c for n in names for c in _citations(n)]
    p.sex = r.val("SEX")
    for c in r.children:
        if c.tag in EVENT_TAGS:
            e = _event(c)
            p.events.append(e)
            p.citations += e.citations
        elif c.tag == "FAMC":
            p.famc.append(c.value)
        elif c.tag == "FAMS":
            p.fams.append(c.value)
        elif c.tag == "SOUR":
            p.citations.append(Citation(c.value if c.value.startswith("@") else "",
                                        c.val("PAGE"), c.val("_APID"), c.val("NOTE")))
        elif c.tag == "NOTE":
            p.notes.append(c.value)
    return p


def _family(r: Node) -> Family:
    f = Family(xref=r.xref, husb=r.val("HUSB"), wife=r.val("WIFE"),
               children=[c.value for c in r.all("CHIL")])
    f.events = [_event(c) for c in r.children if c.tag in EVENT_TAGS]
    return f


if __name__ == "__main__":
    g = load(sys.argv[1])
    print(f"GEDCOM {g.version}; tree {g.tree_name!r} ({g.tree_id}); exported {g.export_date}")
    print(f"{len(g.people)} people, {len(g.families)} families, {len(g.sources)} sources")
