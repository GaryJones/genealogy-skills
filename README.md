# UK genealogy skills for Claude

Three skills that make Claude faster and cheaper at family history research, especially on Ancestry.com with UK records. They came out of months of real research on an Ancestry tree with Claude in Chrome, and they hold the techniques and pitfalls that otherwise get rediscovered (and paid for in tokens) every session.

| Skill | What it gives Claude |
|---|---|
| **ancestry-research** | How to work an Ancestry tree through Claude in Chrome. It has paste-in JavaScript helpers for throttled searches, reading records without screenshots, a background merge queue for attaching records, adding relatives and editing facts. It also covers the search URL syntax, the main UK collection ids, and the traps (password managers, rate limits, merge boxes that overwrite good data). |
| **gedcom-toolkit** | Dependency-free Python scripts that read a GEDCOM file, or Ancestry's .zip export directly. They give descendant and ancestor lists, and audits: no death, wrongly Living, unsourced facts, missing descriptions, unknown sex, duplicates. They also map each fact to the Ancestry record it cites (from Ancestry's `_APID` tags). |
| **uk-record-sources** | A checked reference to England and Wales, Scottish, Irish and New Zealand sources: GRO, FreeBMD, censuses, the 1939 Register, probate, parish registers, military records and newspapers. It covers what each one covers, the rolling date limits, and how to weigh evidence. |

## Install

### Claude Code (plugin)
```
/plugin marketplace add GaryJones/genealogy-skills
/plugin install uk-genealogy@genealogy-skills
```
Or from a shell:
```
claude plugin marketplace add GaryJones/genealogy-skills
claude plugin install uk-genealogy@genealogy-skills
```

### Claude apps (claude.ai, desktop)
Download a skill's zip from the [`dist/`](dist) folder. In Claude, open **Settings → Capabilities → Skills**, upload the zip, and switch the skill on. Repeat for each skill you want.

## Using them
You don't need to name a skill; Claude picks it up when the task fits. Some examples:

- "Trace the descendants of Mary Smith (b. 1890) to the present day." Claude uses `ancestry-research` and `uk-record-sources`.
- "Here's my latest GEDCOM export: who in my direct line has no death recorded?" Claude uses `gedcom-toolkit`.
- "Which record would tell me Annie's mother's maiden name?" Claude uses `uk-record-sources`.

The Ancestry skill assumes:
- **Claude in Chrome**, with you signed in to Ancestry. Claude never types your passwords.
- **ancestry.co.uk.** The same techniques work on ancestry.com.
- **Your own rules come first.** Add them to your project or CLAUDE.md, for example "ask before linking anyone" or "never delete".

**Tip:** turn your password manager's autofill off for ancestry.co.uk, or use a separate Chrome profile for research. Inline autofill menus are the most common reason a browser session stalls.

## Notes
- Ancestry changes its pages from time to time. If a helper stops working, the SKILL.md explains what it does, so Claude can adapt it.
- Rolling limits (GRO, Irish and NZ indexes) and prices were checked in December 2026.
- The examples use made-up people.

## Licence
MIT
