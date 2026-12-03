// Ancestry search helpers. Paste the whole file into javascript_tool on a tab that is
// already on an Ancestry *search* page (e.g. https://www.ancestry.co.uk/search/), so the
// fetches are same-origin and carry the user's session. Don't navigate this tab while a
// background job runs: navigation wipes window.anc and the job.
//
//   anc.q(coll, query, pages)  -> ["Name|date|place|… #recordId", …]
//   anc.text(coll, id)         -> plain text of a record page (labels and values)
//   anc.field(text, label)     -> value after a label in that text
//   anc.mmn(id)                -> mother's maiden name for a birth record (8782/8912)
//   anc.bg(name, asyncFn)      -> run a long job in the background; read anc.R[name] later
//   anc.wait(name, secs)       -> poll for a background result (keep secs <= 40)
(() => {
  const A = (window.anc = window.anc || {});
  A.gap = A.gap || 3000;          // ms between requests; Ancestry returns 429 if you go faster
  A.last = A.last || 0;
  A.R = A.R || {};
  A.sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  // Throttled GET with back-off on HTTP 429.
  A.get = async (url) => {
    for (let i = 0; i < 5; i++) {
      const wait = Math.max(0, A.last + A.gap - Date.now());
      if (wait) await A.sleep(wait);
      A.last = Date.now();
      const res = await fetch(url, { credentials: "include" });
      if (res.status === 429) { A.last = Date.now() + 20000 * (i + 1); continue; }
      if (!res.ok) return "";
      return await res.text();
    }
    return "";
  };

  // Compact one result row: drops "Other possible values" noise and repeated separators.
  A.clean = (s) =>
    s.replace(/Other possible values:[^|]*/g, "")
      .replace(/ \| Primary record/, "")
      .replace(/(Jan-Feb-Mar|Apr-May-Jun|Jul-Aug-Sep|Oct-Nov-Dec) \| /, "")
      .replace(/\s+\|\s+/g, "|");

  // Search one collection. `query` is the URL query string without count/pg, e.g.
  //   "name=Ida_Hartwell&name_x=_1&birth=1901&birth_x=1-0-0"
  A.q = async (coll, query, pages = 1) => {
    const out = [];
    for (let pg = 1; pg <= pages; pg++) {
      const html = await A.get(`/search/collections/${coll}/?${query}&count=50&pg=${pg}`);
      const doc = new DOMParser().parseFromString(html, "text/html");
      const rows = [...doc.querySelectorAll("tr")].filter((r) => r.querySelector('a[href*="records/"],a[href*="discoveryui-content/view/"]'));
      for (const r of rows) {
        if (/Non primary/.test(r.innerText)) continue;
        const a = r.querySelector('a[href*="records/"],a[href*="discoveryui-content/view/"]');
        const id = (a.getAttribute("href").match(/(?:records|view)\/(\d+)/) || [])[1];
        const cells = [...r.querySelectorAll("td")]
          .map((t) => t.innerText.replace(/\s+/g, " ").trim())
          .filter((x) => x && !/^View/.test(x));
        out.push(A.clean(cells.join(" | ")) + " #" + id);
      }
      if (rows.length < 50) break;
    }
    return out;
  };

  // Plain text of a record page (works on the server-rendered HTML; no navigation needed).
  A.text = async (coll, id) => {
    const html = await A.get(`/search/collections/${coll}/records/${id}`);
    return html.replace(/<script[\s\S]*?<\/script>/g, " ").replace(/<style[\s\S]*?<\/style>/g, " ")
      .replace(/<[^>]+>/g, " ").replace(/&amp;/g, "&").replace(/&#39;|&rsquo;/g, "'").replace(/\s+/g, " ");
  };
  // The 60 characters after a label, e.g. anc.field(t, "Birth Date") -> "15 Aug 1896 Residence …".
  // Good enough to eyeball; trim it yourself.
  A.field = (text, label, len = 60) => {
    const i = text.indexOf(label);
    return i < 0 ? "" : text.slice(i + label.length, i + label.length + len).trim();
  };

  // Mother's maiden name of a GRO birth index entry (collection 8782 by default).
  A.mmn = async (id, coll = "8782") => {
    const html = await A.get(`/search/collections/${coll}/records/${id}`);
    const m = html.match(/Mother[^"]{0,40}Maiden[^"]{0,20}"[^"]*"[^"]*"([A-Za-z' -]+)"/) ||
      html.match(/MotherMaidenName[^A-Za-z]{1,20}([A-Za-z' -]+)/i) ||
      html.replace(/<[^>]+>/g, " ").match(/Mother'?s maiden (?:surname|name)\s+([A-Za-z' -]+?)\s{2,}/i);
    return m ? m[1].trim() : "?";
  };

  // Background jobs: javascript_tool calls time out after ~45 s, but page scripts keep
  // running. Start long scans with bg() and collect them with wait() in later calls.
  A.bg = (name, fn) => {
    A.R[name] = "pending";
    fn().then((v) => (A.R[name] = v)).catch((e) => (A.R[name] = "ERR " + e.message));
    return "started " + name;
  };
  A.wait = async (name, secs = 40) => {
    for (let t = 0; t < secs && A.R[name] === "pending"; t += 4) await A.sleep(4000);
    return A.R[name];
  };

  return "anc ready: q, text, field, mmn, bg, wait";
})();
