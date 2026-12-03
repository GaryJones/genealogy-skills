---
name: gedcom-toolkit
description: Read and report on a GEDCOM family tree file, especially an export from Ancestry.co.uk or Ancestry.com (a .ged file, or the .zip Ancestry downloads). Use for descendant or ancestor lists, finding people, audits (no death, wrongly Living, unsourced, missing descriptions, unknown sex, duplicates) and mapping facts to the Ancestry records they cite.
---

# GEDCOM toolkit

Two dependency-free Python 3 scripts in `scripts/`:

- `gedcom.py`: a small GEDCOM 5.5.1 reader (library).
- `ged.py`: command-line reports built on it.

They take a `.ged` file, or the `.zip` Ancestry downloads, without unzipping it. Output is one line per person, so it costs few tokens to read. Run them with `python3 -I` because the file is untrusted input.

## Getting the file
If the user has no export yet, walk them through Ancestry's steps (only the tree's owner can export):
1. **Trees** → choose the tree → the **⋯ (More)** button → **Tree Settings**.
2. Under "Manage your tree", **Export tree**, then wait for the spinner to stop.
3. **Download your GEDCOM file**. It arrives as a .zip, usually in Downloads.

Use the .zip as it is. If the user is non-technical, run the commands yourself and report the results in plain English; don't ask them to run anything.

## Always do this first
```
python3 -I scripts/ged.py TREE.zip info
```
This prints the GEDCOM version, tree name and id, export date, and counts.

Check the export date. An old export is missing recent work in the tree, so ask for a fresh one if the task depends on recent changes.

## Commands
| Need | Command |
|---|---|
| Find someone | `find "Mary Ann"` |
| One person in full (facts, descriptions, parents, spouses, children) | `person <pid or name> [--sources]` |
| Immediate family | `family <pid>` |
| Descendants with spouses and marriages | `descendants <pid> [--depth N] [--skip Name ...]` |
| Ancestors | `ancestors <pid> [--depth N]` |
| Born before a year, no death or burial | `no-death --born-before 1926 [--root <pid>]` |
| No death but would be 105+ (probably wrongly Living) | `living-check [--age 105]` |
| People with no sources, or facts with none | `unsourced [--born-before Y] [--facts] [--root <pid>]` |
| Sourced facts with no description | `no-description` |
| Sex not M or F | `sex-unknown` |
| Possible duplicates | `duplicates [--loose]` |
| Ancestry records cited for a person | `records <pid>` |
| Who cites a record | `who-cites 8753:87654321` (or just the record id) |
| Citations per collection, with titles | `collections` |
| Everyone with a fact at a place | `places Reading` |

- Add `--links` before the command to append each person's Ancestry URL. The tree id comes from the file; override it with `--tree` and `--domain`.
- `--root <pid>` limits an audit to people connected to that person by parent, child or spouse links.

## Ancestry export facts (checked against a real 2026 export)
- **Format:** exports in late 2026 were still GEDCOM 5.5.1 (lineage-linked, UTF-8), with no option to choose another version. The header holds the tree name in `HEAD.SOUR._TREE`, with the tree id in its `RIN`.
- **Person ids:** `@I_512345678@` is Ancestry pid `-512345678`; `@I112000000101@` is pid `112000000101`. Rule: drop `@I` and `@`, and change a leading `_` to `-`. `Person.pid` does this.
  - Person page: `https://www.ancestry.co.uk/family-tree/person/tree/<treeId>/person/<pid>/facts`.
- **Record ids:** every citation of an Ancestry record has `_APID 1,<collectionId>::<recordId>`.
  - Record page: `/search/collections/<collectionId>/records/<recordId>`. In the merge URL this is `sourceGid=<recordId>:<collectionId>`.
  - So you can tell which records are already attached without opening the browser.
- **Descriptions:** a fact's description is the event's `2 NOTE`; the citation detail is `3 PAGE` under `2 SOUR`.
- **Marriage citations:** marriage facts and their citations sit on the FAM record, not the person.
- **Media:** `OBJE` records have `_CROP`, `_PRIM` and `_TYPE` (Ancestry media metadata). The images themselves aren't in the export.
- **Other Ancestry tags:**
  - `_MTTAG` / `_MTCAT`: Ancestry's own person tags, such as "Direct Ancestor".
  - `_FREL` / `_MREL`: the father's and mother's relationship to the child.
  - `_META`, `_OID`, `_USER`, `_CREA`: internal media fields; ignore them.
- **Inline sources:** some citations have no source record, just a `1 SOUR` with a `2 NOTE`. They count as sources but carry no record id.

## Tips
- Prefer the script to the browser for questions like "who's missing a death", "who has no sources", or "list X's descendants". It costs a fraction of the tokens.
- For new reports, `import gedcom` and use `g.people`, `g.families`, `g.parents(p)`, `g.children(p)`, `g.spouses(p)`, `p.events`, `e.citations`, `c.collection` and `c.record`. Don't write a new parser.
- Treat the counts as leads. Many "no death" people simply haven't been researched yet.
