# UK genealogy skills for Claude

Helpers that make Claude better, faster and cheaper at family history research, especially with an Ancestry.co.uk tree. You don't need to be technical to use them: install once, then just talk to Claude about your family.

## What's inside
| Skill | What it does for you |
|---|---|
| **Ancestry research** | Lets Claude work in your Ancestry tree through your Chrome browser. It can search records, read them, attach them to people, add relatives and fill in facts, and help you work through your DNA matches, without the slow trial and error. |
| **GEDCOM toolkit** | Lets Claude read a download of your whole tree in seconds. It can answer "who's missing a death date?", "list all of Mary's descendants" or "which people have no sources?" |
| **UK record sources** | A guide to which records exist, what years they cover and where to find them: the GRO, FreeBMD, censuses, the 1939 Register, wills, parish registers, military records, Scotland, Ireland and New Zealand. |

---

## Getting started in the Claude desktop app (no coding needed)

### What you need
- The **Claude desktop app** (Mac or Windows) on a paid plan (Pro, Max, Team or Enterprise).
- **Google Chrome** with the **Claude in Chrome** extension, signed in with the same Claude account. This lets Claude use Ancestry for you.
- An **Ancestry** subscription, signed in within Chrome.

### Step 1: install the plugin (about a minute)
1. Open the Claude desktop app.
2. In the left sidebar, click **Customize**, then **Plugins**.
3. Click **Add marketplace** (it may sit under an **Add** button), choose to add from a repository, and paste:
   ```
   GaryJones/genealogy-skills
   ```
4. Find **uk-genealogy** in the list and click **Install**.

That's it. When a new version comes out, click **Update** on the marketplace.

### Step 2: try it
Start a new conversation and ask in plain English. For example:

- "Using my Ancestry tree, find out who my great-grandmother Annie Smith (born about 1890, St Albans) married, and add her husband and children."
- "Here's my tree download. Which of my direct ancestors have no death recorded?"
- "Where would I find my grandfather's mother's maiden name? He was born in 1925 in Leeds."

Claude picks the right skill by itself. It will open Ancestry in your Chrome, so keep Chrome open and signed in.

### Getting a download of your tree (for the GEDCOM toolkit)
On Ancestry: **Trees** → your tree → the **⋯ (More)** button → **Tree Settings** → **Export tree** → wait → **Download your GEDCOM file**. You'll get a `.zip` file in your Downloads folder. Give it to Claude as it is; there's no need to unzip it.

### What you'll see while Claude works
When Claude searches Ancestry, it opens a single Chrome tab on Ancestry's search page, and then the page mostly sits still. **That doesn't mean nothing is happening.**

Behind that tab, Claude is sending searches and record lookups straight to Ancestry, using the tab only so they run as you (signed in). It's like typing commands into the browser's developer console. It reads the results as text and never needs to show each page on screen. A search that would take a dozen page loads by clicking happens quietly in the background, about one request every 3 seconds so Ancestry doesn't block it.

Why it works this way:
- **Much cheaper.** A few lines of results cost Claude far less than reading a whole web page or a screenshot of it. You get more research for the same usage.
- **Faster and steadier.** No waiting for pages to draw, no pop-ups or adverts getting in the way, and no clicking in the wrong place.
- **Reading only.** The quiet approach is for searching and reading records. When Claude adds people or attaches records to your tree, it uses the tree pages themselves, so you'll see those changes happen.

**How much difference does it make?** A real example: finding someone's mother and stepfather from her birth record, meaning her birth entry, her parents' marriage, her mother's birth and her mother's second marriage. That took about 20–25 lookups. Rough figures (estimates, not exact measurements):

| | Background searching (this skill) | Loading each page |
|---|---|---|
| Steps Claude takes | 3–4 | about 40–60 |
| Time | 2–3 minutes | about 10–15 minutes |
| Usage (tokens) | about 5,000 | about 60,000–120,000 |

That's roughly 15–20 times less usage and 4–5 times quicker. The gap grows with bigger jobs: a sweep like "every Smith birth in Hampshire, 1970–85, whose mother was a Jones" is one step this way but dozens of page loads the other way.

If a search is taking a while, Claude is usually working through a long list in the background. Long searches can take a minute or two.

### Tips for a smooth session
- **Tell Claude your rules** at the start of a conversation (or in a project's instructions). For example: "Ask me before adding anyone to the tree", "Never delete anything", or "Give me the Ancestry link for anything you want me to check".
- **Password managers** (1Password, LastPass, Bitwarden) can pop up over Ancestry's forms and stall Claude. Turn off autofill for ancestry.co.uk, or keep a separate Chrome profile for family history.
- **Don't resize the Chrome window** while Claude is working in it.
- **Claude never types your passwords** or buys anything. If a site asks you to sign in, Claude will ask you to do it.

### Prefer not to use plugins?
Download the three `.zip` files from the [`dist`](dist) folder (click a file, then the download button). In the Claude app, go to **Settings → Capabilities → Skills**, add a skill by uploading one of the zips, and switch it on. Do this for each of the three.

---

## For Claude Code users
```
/plugin marketplace add GaryJones/genealogy-skills
/plugin install uk-genealogy@genealogy-skills
```

## Notes
- Built on Ancestry.co.uk; Ancestry.com works the same way.
- Ancestry changes its website from time to time. If something stops working, Claude can usually adapt, because each skill explains what its helpers do.
- Record date limits and prices were checked in December 2026.
- The examples use made-up people.

## Licence
MIT
