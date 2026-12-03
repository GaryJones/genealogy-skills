// Ancestry tree-page helpers. Paste into javascript_tool on a person's /facts page.
// Re-paste after every navigation (it wipes them).
//
// Coordinates: Claude in Chrome screenshots use a "coordinate frame" (e.g. 1568x755) that
// is smaller than the CSS viewport. Set anc.frameW to the frame width the screenshot tool
// reports; every coordinate returned below is already converted to that frame, so it can
// go straight into a computer left_click.
//
//   anc.no1P()                      stop password managers grabbing new inputs (run first)
//   anc.setv(el, value)             set an input/textarea so React notices
//   anc.links(regex)                person links on the page: "Name pid"
//   anc.facts()                     the timeline facts as text
//   anc.at(selectorOrElement)       centre of an element, in screenshot coordinates
//   anc.saveBtn()                   centre of the last visible "Save" button
//   anc.openAdd(role, {lname, parent})  open Add family > Son/Daughter/Spouse/Father/Mother
//   anc.openFact(type, {date, desc})    open the timeline "Add" fact dialog and pre-fill it
//   anc.factEditBtn(label)          centre of the Edit button on a timeline fact (select it first)
(() => {
  const A = (window.anc = window.anc || {});
  A.frameW = A.frameW || 1568;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const k = () => innerWidth / A.frameW;
  const visible = (e) => e && e.offsetParent !== null;

  A.no1P = () => {
    const mark = () => document.querySelectorAll("input:not([data-1p-ignore])").forEach((i) => {
      i.setAttribute("data-1p-ignore", "true");
      i.setAttribute("data-lpignore", "true");
      i.setAttribute("autocomplete", "off");
    });
    mark();
    if (!A._obs) {
      A._obs = new MutationObserver(mark);
      A._obs.observe(document.body, { childList: true, subtree: true });
    }
    return "password-manager guard on";
  };

  A.setv = (el, v) => {
    if (typeof el === "string") el = document.querySelector(el);
    const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype
      : el.tagName === "SELECT" ? HTMLSelectElement.prototype : HTMLInputElement.prototype;
    Object.getOwnPropertyDescriptor(proto, "value").set.call(el, v);
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    return el.value;
  };

  A.links = (re = /./) => [...new Set([...document.querySelectorAll('a[href*="/person/"]')]
    .map((a) => `${a.innerText.replace(/\s+/g, " ").trim()} ${(a.href.match(/person\/(-?\d+)/) || [])[1]}`)
    .filter((t) => re.test(t) && !/^(Facts|Hints|Gallery|LifeStory)/.test(t)))].join("\n");

  A.facts = () => [...document.querySelectorAll(".card.LifeEvent")]
    .map((c) => c.innerText.replace(/Select fact|Edit/g, "").replace(/\s+/g, " ").trim()).join("\n");

  A.at = (sel) => {
    const e = typeof sel === "string" ? document.querySelector(sel) : sel;
    if (!e) return null;
    const r = e.getBoundingClientRect();
    return [Math.round((r.x + r.width / 2) / k()), Math.round((r.y + r.height / 2) / k())];
  };

  A.saveBtn = (label = /^(Save|Add)$/) =>
    A.at([...document.querySelectorAll("button")].filter((b) => label.test(b.innerText.trim()) && visible(b)).pop());

  // Opens the add-relative panel and fills what can safely be set by script.
  // Returns field positions; type dates and places with real clicks + typing.
  A.openAdd = async (role, { lname, parent } = {}) => {
    A.no1P();
    scrollTo(0, 0);
    let b = [...document.querySelectorAll("button")].find((e) => e.innerText.trim() === role && visible(e));
    if (!b) {
      [...document.querySelectorAll("button")].find((e) => /Add family/.test(e.innerText)).click();
      await sleep(1000);
      b = [...document.querySelectorAll("button")].find((e) => e.innerText.trim() === role && visible(e));
    }
    if (!b) return `no "${role}" option`;
    b.click();
    await sleep(3500);                       // the panel slides in; earlier clicks miss it
    if (lname && document.querySelector("#lname") && document.querySelector("#lname").value !== lname)
      A.setv("#lname", lname);
    if (parent) {
      const lab = [...document.querySelectorAll("label")]
        .find((l) => l.innerText.includes(parent) && visible(l) && l.querySelector("input[type=radio]"));
      if (lab && !lab.querySelector("input").checked) lab.querySelector("input").click();
    }
    const checked = [...document.querySelectorAll("input[type=radio]")].filter((x) => x.checked)
      .map((x) => x.parentElement.innerText.trim()).join(" | ");
    const pos = {};
    for (const id of ["fname", "lname", "bdate", "bplace", "ddate", "dplace"]) {
      const p = A.at("#" + id);
      if (p) pos[id] = p.join(",");
    }
    pos.save = (A.saveBtn() || []).join(",");
    return JSON.stringify({ checked, pos });
  };

  // Timeline "Add" > fact type. Date and description are set by script; the place must be
  // typed (the field is focused and selected for you), then pick the first suggestion.
  A.openFact = async (type, { date, desc } = {}) => {
    A.no1P();
    scrollTo(0, 0);
    [...document.querySelectorAll("button")].filter((b) => /^Add$/.test(b.innerText.trim()) && visible(b))[0].click();
    await sleep(2000);
    const sel = [...document.querySelectorAll("select")].filter(visible).pop();
    const opt = [...sel.options].find((o) => o.text === type);
    if (!opt) return `no fact type "${type}"`;
    A.setv(sel, opt.value);
    await sleep(1500);
    if (date) A.setv("#date", date);
    if (desc) A.setv("#description", desc);
    const loc = document.querySelector("#location");
    if (loc) { loc.focus(); loc.select(); }
    const spouse = [...document.querySelectorAll("div")].filter((d) => /^Spouse/.test(d.innerText) && visible(d))
      .map((d) => d.innerText.replace(/\s+/g, " ").slice(0, 60)).pop() || "";
    return JSON.stringify({ location: A.at("#location"), add: A.saveBtn(), spouse });
  };

  // Edit button of a fact card. Click the card physically first, then call this.
  A.factEditBtn = (label) => {
    const card = [...document.querySelectorAll(".card.LifeEvent")]
      .find((c) => c.innerText.split("\n").map((s) => s.trim()).includes(label));
    if (!card) return "no card " + label;
    const b = [...card.querySelectorAll("button")].find((x) => /Edit/.test(x.innerText));
    return b ? A.at(b) : { card: A.at(card), note: "click the card first, then ask again" };
  };

  return "anc ready: no1P, setv, links, facts, at, saveBtn, openAdd, openFact, factEditBtn";
})();
