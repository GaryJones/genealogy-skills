# UK genealogy skills for Claude

Helpers that make Claude better, faster and cheaper at family history research, especially with an Ancestry.com tree and UK records. You don't need to be technical to use them: install once, then just talk to Claude about your family.

## What's inside
| Skill | What it does for you |
|---|---|
| **Ancestry research** | Lets Claude work in your Ancestry tree through your Chrome browser. It can search records, read them, attach them to people, add relatives and fill in facts, without the slow trial and error. |
| **GEDCOM toolkit** | Lets Claude read a download of your whole tree in seconds. It can answer "who's missing a death date?", "list all of Mary's descendants" or "which people have no sources?" |
| **UK record sources** | A guide to which records exist, what years they cover and where to find them: the GRO, FreeBMD, censuses, the 1939 Register, wills, parish registers, military records, Scotland, Ireland and New Zealand. |

---

## Getting started in the Claude desktop app (no coding needed)

### What you need
- The **Claude desktop app** (Mac or Windows) on a paid plan (Pro, Max, Team or Enterprise). Plugins work in **Cowork**, the desktop app's mode for longer tasks, not in ordinary chats.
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
Start a Cowork task and ask in plain English. For example:

- "Using my Ancestry tree, find out who my great-grandmother Annie Smith (born about 1890, St Albans) married, and add her husband and children."
- "Here's my tree download. Which of my direct ancestors have no death recorded?"
- "Where would I find my grandfather's mother's maiden name? He was born in 1925 in Leeds."

Claude picks the right skill by itself. It will open Ancestry in your Chrome, so keep Chrome open and signed in.

### Getting a download of your tree (for the GEDCOM toolkit)
On Ancestry: **Trees** → your tree → the **⋯ (More)** button → **Tree Settings** → **Export tree** → wait → **Download your GEDCOM file**. You'll get a `.zip` file in your Downloads folder. Give it to Claude as it is; there's no need to unzip it.

### Tips for a smooth session
- **Tell Claude your rules** at the start of a task (or in a Cowork project's instructions). For example: "Ask me before adding anyone to the tree", "Never delete anything", or "Give me the Ancestry link for anything you want me to check".
- **Password managers** (1Password, LastPass, Bitwarden) can pop up over Ancestry's forms and stall Claude. Turn off autofill for ancestry.co.uk, or keep a separate Chrome profile for family history.
- **Don't resize the Chrome window** while Claude is working in it.
- **Claude never types your passwords** or buys anything. If a site asks you to sign in, Claude will ask you to do it.

### Prefer not to use plugins?
Download the three `.zip` files from the [`dist`](dist) folder (click a file, then the download button). In the Claude app, go to **Settings → Capabilities → Skills**, add a skill by uploading one of the zips, and switch it on. Do this for each of the three. Skills added this way also work in ordinary chats.

---

## For Claude Code users
```
/plugin marketplace add GaryJones/genealogy-skills
/plugin install uk-genealogy@genealogy-skills
```

## Notes
- Built on ancestry.co.uk; ancestry.com works the same way.
- Ancestry changes its website from time to time. If something stops working, Claude can usually adapt, because each skill explains what its helpers do.
- Record date limits and prices were checked in December 2026.
- The examples use made-up people.

## Licence
MIT
