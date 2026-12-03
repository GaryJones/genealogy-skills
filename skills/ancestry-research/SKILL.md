---
name: ancestry-research
description: Research and edit an Ancestry family tree (Ancestry.co.uk or Ancestry.com) through the browser (Claude in Chrome) cheaply and safely. Use before any Ancestry work, such as searching collections, reading records, attaching records to people, adding relatives or editing facts, triaging or placing DNA matches, and when tracing a family's descendants with UK records.
---

# Ancestry research

How to work on an Ancestry tree through Claude in Chrome without burning tokens or breaking things. It's written for ancestry.co.uk; the same pages exist on ancestry.com.

**House rules come first.** If the user or project gives rules (what needs asking first, citation style, never deleting), follow them; this skill only covers technique.

## Setup (once per session)
1. Use three tabs and don't mix their jobs:
   - **Search tab:** on `https://www.ancestry.co.uk/search/`. Paste `scripts/search.js`, then search by script; don't navigate this tab while jobs run.
   - **Merge tab:** on any page of the tree. Paste `scripts/merge.js`.
   - **Work tab:** person pages and record pages. Paste `scripts/tree.js` after each navigation.
2. Find the tree id in any tree URL (`/family-tree/person/tree/<treeId>/person/<pid>/facts`).
3. If a GEDCOM export is available, use the `gedcom-toolkit` skill for "who is missing what" questions before opening the browser.

## Golden rules
- **Tell the user what to expect.** Script searches leave the tab looking idle, so the first time you search in a session, say in one line that you are querying Ancestry in the background and the page won't change.
- **Read with scripts, not screenshots.** Use `anc.q` and `anc.text` for searches and records, and `anc.facts()` and `anc.links()` for person pages. Screenshots cost far more; use them only to check a form before saving, at a small scale (0.4–0.6).
- **Throttle.** Ancestry returns HTTP 429 after about 10 fast requests. `anc.get` spaces requests 3 s apart and backs off on 429. Run only one scanning job at a time.
- **Calls time out at about 45 s.** For anything longer, start it with `anc.bg(name, fn)` and collect it with `anc.wait(name, 40)` in later calls.
- **Keep results short.** Return no more than about 1,500 characters per call; filter rows in JS before returning them.
- **Batch browser actions** with browser_batch: click, wait, type and check in one call.
- **Check, then save.** Before any physical Save, read the form values back by script or zoom into the panel.

## Searching (search tab)
```js
await anc.q('8753', 'name=Edith_Hartwell&name_x=_1&spouse=_Palmer&spouse_x=_1')
// -> ["Edith M Hartwell|Oct 1927| Hackney|London|William R Palmer #60000001"]
```
- The query syntax is in `references/search-syntax.md`; collection ids are in `references/collections.md`.
- Each row ends with `#recordId`. The record page is `/search/collections/<coll>/records/<id>`, and the merge id is `<id>:<coll>`.
- **Mother's maiden name:** for births from Q3 1911, `anc.mmn(id)` gets it from the record. The `mother=` search filter only ranks results, so check each hit with `anc.mmn`.
- **Record details without navigating:** `t = await anc.text(coll, id)`, then `anc.field(t, 'Birth Date')`. It works for the 1939 Register, census, marriage page-mates ("Records on Page") and so on.
  - Household members and their record ids show only on the rendered page: navigate the work tab, then read `[...document.querySelectorAll('a[href*="61596/records/"]')]`.

## Attaching records (merge tab)
```js
anc.merge(TREE, [
  [pid, '40000001:8782', [], ['Name']],            // birth index: set the name only
  [pid, '40000002:8753', ['Cole'], []],         // marriage: add the spouse and the marriage
  [pid, '40000003:7579',  [], ['Death']],           // death: update the death fact
]);
// then poll: anc.QR.join('\n') until the last line is DONE (about 15 s per job)
```
What each box does (learnt the hard way):
- **New facts are added even when nothing is ticked.** "Merge this fact" is only for replacing a value the tree already has.
- **Don't tick Birth when merging a birth index entry.**
  - It replaces an exact date with the quarter.
  - The index's county text can turn the place into nonsense like "St Albans, Norfolk".
  - Tick Name only, and type the birth date and place yourself.
- **Don't tick Name on a married woman's death or later record.** It renames her to her married name; keep the maiden name as the preferred name.
- **Marriage index entries belong to one person.**
  - Merge the tree person's own entry, ticking `Include <spouse>`; this adds the spouse and a linked marriage fact.
  - A post-1916 entry lists the spouse, so search with `spouse=` to find which entry belongs to whom.
  - If you merge the spouse's entry into the person, Ancestry treats the record as describing someone else.
- **Include can create a duplicate.** If the tree already has a sparse spouse (e.g. surname only), ticking Include may add a second person. Merge without Include, then add the marriage fact by hand (below), or check with `anc.inspectMerge` first.
  - Sometimes Include does link to the existing spouse but leaves the name blank. Fix that by merging the spouse's own index entry with Name ticked.
- **Census and 1939 merges** add a Residence fact with the place as Ancestry has it, often just the county. Edit it afterwards if the address matters.
- **After merging**, check the person's page (`anc.facts()`): the sex of merged spouses (can come out Unknown), whether people are marked Living, and the preferred name.

## Adding a relative (work tab)
```js
await anc.openAdd('Daughter', {lname: 'Marsh', parent: 'Albert'})
// -> {"checked":"New person|Female|Living|Joan M Hartwell and Albert J L Marsh",
//     "pos":{"bdate":"1463,292","bplace":"1463,333","save":"1391,742"}}
```
1. Run `anc.no1P()` first; `openAdd` does this for you. Password managers (1Password) hijack name fields. When that happens every tool call fails with "Cannot access a chrome-extension:// URL": reload the page and start again.
2. **Leave the first name blank.** Merge the birth index entry afterwards with Name ticked; it fills in the full forenames. Surnames can be set by script, as `openAdd` does.
3. Wait about 1 s after opening, then click and type the date and the place at the returned positions. The first click while the panel is still sliding in is lost, so read the values back before saving.
4. Click the place field, type, then click the panel header to close the suggestions. Read `#bdate` and `#bplace` back, then physically click `save`.
5. Set Deceased or Living sensibly (someone born 105+ years ago is deceased).
6. Get the new pid with `anc.links(/Surname/)`.

Sometimes "Add family" opens a centred dialog instead of the side panel. The ids are the same but the positions differ, so always use the positions `openAdd` returns.

## Adding or editing a fact (work tab)
- **New fact (e.g. a marriage):** run `await anc.openFact('Marriage', {date: 'Oct 1950', desc: '…'})`.
  - The place field is focused and selected: type the place, wait 1.5 s, click the first suggestion, then click `add`.
  - For a marriage, check the returned `spouse`; Ancestry picks the spouse automatically.
- **Existing fact:**
  1. Physically click the fact card, then `anc.factEditBtn('Birth')` for the Edit button, and click it.
  2. Set `#date` and `#description` with `anc.setv`.
  3. For the place, run `el=document.querySelector('#location'); el.focus(); el.select()`, then type over it and pick a suggestion. Setting `#location` by script alone leaves Save disabled.
- **Name:** the Name card's dialog has `#givenName` and `#surname`. Focus and select each, type, and Save.

## Physical clicks
Screenshots report a coordinate frame (e.g. 1568×755) smaller than the CSS viewport. `tree.js` converts positions using `anc.frameW`, which defaults to 1568; set it to the frame width the screenshot tool reports. Measure again after any window resize.

## DNA matches (work tab)
Match pages are client-rendered: navigate, wait about 6 s, then read `main.innerText` by script. A `fetch` of a match page returns an empty shell.
- **Read only by default.** Don't message matches, edit their notes, or connect them to people in the tree unless the user asks. Connect a match only to the person they match as, never to their ancestors. On someone else's kit, never contact matches at all.
- **URLs** (`<kit>` is the tester's sample id, `<m>` the match's):
  - Compare page: `/dna/matches/<kit>/compare/<m>`. Shared matches: `/dna/matches/<kit>/compare/<m>/shared-matches` (not `/sharedmatches`).
  - Find a match by name: `/dna/matches/<kit>/list?searchName=<name>&name=<name>&currentPage=1`, then read `a[href*="/compare/"]` for the id.
  - A group's members: `/dna/matches/<kit>/list?groupIds=%5B<groupId>%5D&currentPage=1`. Find the group id once by ticking the group under Filter and reading the URL.
- **One match in one call** (relationship, side, cM, common ancestors, tree ids, tree size):
```js
const t=document.querySelector('main').innerText.replace(/\s+/g,' ');
const trees=[...new Set([...document.querySelectorAll('a')].map(a=>(a.href.match(/family-tree\/tree\/(\d+)/)||[])[1]).filter(Boolean))];
[(t.match(/You and[\s\S]{0,130}/)||[''])[0], (t.match(/Common Ancestors[\s\S]{0,250}/)||[''])[0], 'trees:'+trees, (t.match(/[\d,]+ (People|Person)/)||[''])[0]].join(' || ')
```
  Drop the user's own tree id from `trees`. "Parent 1's side" means the user's parents aren't assigned for that match.
- **Shared matches** (name, cM, side) on the shared-matches page:
```js
const L=document.querySelector('main').innerText.split('\n'), out=[];
for (let i=0;i<L.length;i++) if (/^\d[\d,]* cM \|/.test(L[i])) out.push(L[i-3]+' '+L[i].split('|')[0]+L[i-1].replace(' side',''));
out.join('; ')
```
- **The match's tree:**
  - For a small tree, the list view `/family-tree/tree/<id>/listofallpeople?rows=50` gives names, dates and places as page text.
  - `/api/treesui-list/trees/<id>/persons?name=<x>` returns JSON but only a handful of people per query. Don't use it to list a whole tree. It is good for checking whether a surname is in the user's own tree.
- **ThruLines path** behind a "common ancestors" hint:
  1. Click the ancestor's link on the compare page.
  2. Click "Expand collapsed … generations".
  3. Read the text after "Relationship path".

  It names every generation as the match's tree has them. These are hints only: verify each step with records.
- **Adding a match to a group:** `find` refs on the hidden group panel go stale, and a click on Save while it is disabled does nothing. Click by aria-label in one script:
```js
const sl=ms=>new Promise(r=>setTimeout(r,ms)), btn=t=>[...document.querySelectorAll('button')].find(b=>(b.getAttribute('aria-label')||b.textContent).trim()===t);
(btn('Add/edit group')||btn('Add to group')).click(); await sl(2000);
const a=btn('Add to <Group name>');
if (a&&!a.disabled) { a.click(); await sl(800); btn('Save group').click(); await sl(3000); 'added' } else { btn('Cancel')?.click(); 'already in' }
```
  The count shown in the panel lags. Check membership with the group list URL instead.
- **Triage order:**
  1. The match summary.
  2. Shared matches: do they sit in a cluster that is already placed?
  3. The match's tree: shared surnames and places.
  4. ThruLines, if offered.

  A single segment under about 15 cM, with no placed shared matches and no overlap, is rarely worth more work.

## Other sites
- **GRO** (gro.gov.uk): full forenames, mothers' maiden names for births and ages at death. Login needed; never type the password for the user. See `uk-record-sources`.
- **FreeBMD:** the old site is freebmd.org.uk; the newer interface is https://www.freebmd2.org.uk/. Searches POST a form with an authenticity token. Submit the page's own form by script (`document.querySelector('form').submit()`), then read the result table.

## When stuck
- **CDP timeout or frozen tab:** a fetch loop ran in the foreground. Next time use `anc.bg`; for now, reload and paste the helpers again.
- **"Detached while handling command":** wait 2 s and retry once.
- **Same failure two or three times:** stop and tell the user what you tried.
