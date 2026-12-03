// Ancestry merge queue. Paste into javascript_tool on a tab that is on any page of the
// user's tree (e.g. a person's /facts page), and keep that tab still while it runs.
//
// Each job opens Ancestry's own "merge record into person" page in a hidden iframe, ticks
// the boxes you ask for, and clicks the last "Save to tree" button.
//
//   anc.merge(treeId, [[pid, "recordId:collectionId", includeNames, factTypes], …])
//     includeNames: tick "Include <name>" boxes whose text contains one of these strings
//                   (e.g. ["Cole"] to add the spouse from a marriage-index entry)
//     factTypes:    tick "Merge this fact" for these types: "Name", "Birth", "Death",
//                   "Marriage", "Residence", … (only needed when the tree already has
//                   that fact and you want the record's value to replace it)
//   anc.QR                                       -> progress lines; last line "DONE"
//   anc.inspectMerge(treeId, pid, gid)           -> list the boxes on one merge page
//
// Read anc.QR in short calls (anc.wait-style), never a single wait over 40 s.
(() => {
  const A = (window.anc = window.anc || {});
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const frame = async (src, loadMs) => {
    const f = document.createElement("iframe");
    f.style.cssText = "width:1400px;height:900px;position:fixed;left:-3000px;top:0";
    f.src = src;
    document.body.appendChild(f);
    await sleep(loadMs);
    return f;
  };
  const mergeUrl = (tree, pid, gid) =>
    `/merge/tree/${tree}/person/${pid}?sourceGid=${gid}&xkcd=1&usePUBJs=true`;

  A.inspectMerge = async (tree, pid, gid, loadMs = 10000) => {
    const f = await frame(mergeUrl(tree, pid, gid), loadMs);
    const d = f.contentDocument;
    const out = [...d.querySelectorAll("input[type=checkbox]")].map((cb) =>
      `${cb.id} ${cb.checked ? "[x]" : "[ ]"} ${(cb.parentElement.parentElement.innerText || "").replace(/\s+/g, " ").slice(0, 70)}`);
    f.remove();
    return out.join("\n");
  };

  A.merge = (tree, jobs, loadMs = 10000) => {
    A.QR = [];
    (async () => {
      for (const [pid, gid, include = [], facts = []] of jobs) {
        const f = await frame(mergeUrl(tree, pid, gid), loadMs);
        try {
          const d = f.contentDocument;
          const ticked = [];
          for (const cb of d.querySelectorAll("input[type=checkbox]")) {
            const id = cb.id || "";
            if (/^checkbox-\d+:\d+/.test(id)) {               // "Include <person>" boxes
              const t = (cb.parentElement.parentElement.innerText || "").replace(/\s+/g, " ").slice(0, 60);
              const want = include.some((n) => t.includes(n));
              if (want !== cb.checked) cb.click();
              if (want) ticked.push(t.slice(0, 40));
            } else {
              const m = id.match(/^checkbox-([A-Za-z]+)-/);     // "Merge this fact <Type>"
              if (m && facts.includes(m[1]) && !cb.checked) { cb.click(); ticked.push(m[1]); }
            }
          }
          await sleep(800);
          const save = [...d.querySelectorAll("button")].filter((b) => /Save to tree/.test(b.innerText)).pop();
          if (save) {
            save.click();
            await sleep(5000);
            A.QR.push(`${pid} ${gid} saved ${ticked.join("; ")}`);
          } else A.QR.push(`${pid} ${gid} NO SAVE BUTTON (page slow? record already merged?)`);
        } catch (e) {
          A.QR.push(`${pid} ${gid} ERR ${e.message}`);
        }
        f.remove();
      }
      A.QR.push("DONE");
    })();
    return `queued ${jobs.length}`;
  };

  return "anc ready: merge, inspectMerge, QR";
})();
