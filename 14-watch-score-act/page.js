"use strict";
/* Draws the list for a person to rate. It reads the boxes on the page and nothing else, and it never saves or sends anything.
   Every decision about a notice is made in watch.js, where it is tested. */
(() => {
  const el = id => document.getElementById(id);
  const make = (tag, props = {}, ...kids) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...kids);
    return node;
  };
  const VIEWS = [
    ["all", "Everything", () => true],
    ["rate", "For you to rate", entry => entry.status === "pick" || entry.status === "maybe"],
    ["draft", "To draft", entry => entry.status === "to draft"],
    ["passed", "Passed", entry => entry.status === "passed"],
    ["unread", "Not read yet", entry => entry.status === "unread" || entry.status === "waiting"],
    ["dropped", "Dropped by the rules", entry => entry.status === "dropped"],
    ["no", "The AI said no", entry => entry.status === "no"],
  ];
  const list = text => text.split(",").map(word => word.trim()).filter(Boolean);
  const copyText = (text, button, label) => {
    const done = () => { button.textContent = "Copied"; setTimeout(() => (button.textContent = label), 1500); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => window.prompt("Copy this:", text));
    else window.prompt("Copy this:", text);
  };
  const SAMPLE = "This is the sample: three notice boards checked for a small business. The business, the boards and the buyers are made up, so the links lead nowhere.";
  let ledger = null, profile = null, shown = "all", mine = false, rated = new Set();

  function rateRow(entry) {
    const row = make("div", { className: "rate" });
    // A note already given stays in the box, so changing only the rating doesn't wipe it.
    const note = make("input", { type: "text", placeholder: "A note, if you like", value: entry.note || "" });
    note.setAttribute("aria-label", "Note on notice " + entry.n);
    for (const rating of [1, 2, 3, 4, 5]) {
      const button = make("button", { type: "button", textContent: String(rating) });
      button.setAttribute("aria-label", "Rate notice " + entry.n + " " + rating + " out of 5");
      button.addEventListener("click", () => {
        ledger = Watch.rate(ledger, [{ n: entry.n, rating, note: note.value }]).ledger;
        rated.add(entry.n);
        draw();
        // The card that held this button has moved. Put the keyboard on the heading above the list.
        el("short-head").focus();
      });
      row.append(button);
    }
    row.append(note);
    return row;
  }

  function card(entry) {
    const box = make("article", { className: "notice " + entry.status.replace(" ", "-") });
    box.append(make("h3", { textContent: entry.title }),
      make("p", { className: "meta", textContent: entry.buyer + (entry.deadline ? ". Closes " + entry.deadline : "") + ". Found on " + entry.source + ". Notice " + entry.n + "." }));
    if (entry.read) box.append(make("p", {}, make("b", { textContent: "The AI said " + entry.verdict + ": " }), entry.read));
    if (entry.text) box.append(make("p", { className: "text", textContent: entry.text }));
    if (/^https?:\/\//i.test(entry.link)) box.append(make("p", {}, make("a", { href: entry.link, rel: "noopener noreferrer", target: "_blank", textContent: "Open the notice" })));
    if (entry.status === "to draft") {
      box.append(make("p", {}, make("b", { textContent: "You rated it " + entry.rating + ". " }), entry.note));
      const button = make("button", { type: "button", textContent: "Copy a request for a draft reply" });
      button.addEventListener("click", () => {
        try {
          copyText(Watch.draftPrompt(profile, entry), button, "Copy a request for a draft reply");
        } catch (error) {
          el("fault").textContent = error.message;
        }
      });
      // The rating row stays, so a slip of the finger can be put right.
      box.append(button, make("p", { className: "meta", textContent: "Change your rating:" }), rateRow(entry));
    } else box.append(rateRow(entry));
    return box;
  }

  function draw(focus) {
    const waiting = ledger.entries.filter(entry => entry.status === "pick" || entry.status === "maybe");
    const drafts = ledger.entries.filter(entry => entry.status === "to draft");
    el("short-count").textContent = waiting.length + " to rate, " + drafts.length + " to draft.";
    el("short").replaceChildren(...waiting.concat(drafts).map(card));
    if (!waiting.length && !drafts.length) el("short").append(make("p", { textContent: "Nothing is waiting for you." }));
    el("views").replaceChildren(...VIEWS.map(([id, label, test]) => {
      const button = make("button", { type: "button", textContent: label + " (" + ledger.entries.filter(test).length + ")" });
      button.setAttribute("aria-pressed", String(id === shown));
      button.addEventListener("click", () => { shown = id; draw(id); });
      // Redrawing replaces the button that was pressed. Give the keyboard its place back.
      if (id === focus) setTimeout(() => button.focus());
      return button;
    }));
    const keep = VIEWS.find(view => view[0] === shown)[2];
    el("all").replaceChildren(...ledger.entries.filter(keep).map(entry => {
      const act = make("td", {}, entry.status);
      if (!["pick", "maybe", "to draft"].includes(entry.status)) {
        const button = make("button", { type: "button", textContent: "Rate it anyway" });
        button.setAttribute("aria-label", "Rate notice " + entry.n + " anyway");
        button.addEventListener("click", () => {
          const row = rateRow(entry);
          button.replaceWith(row);
          row.querySelector("button").focus();
        });
        if (["dropped", "waiting", "unread", "no", "passed"].includes(entry.status)) act.append(" ", button);
      }
      return make("tr", {}, make("td", { textContent: String(entry.n) }), act, make("td", {}, make("b", { textContent: entry.buyer }), ". " + entry.title),
        make("td", { textContent: entry.deadline || "" }), make("td", { textContent: entry.source }),
        make("td", { textContent: entry.reason + (entry.by === "Person" ? "." + (entry.verdict ? " The AI said " + entry.verdict + "." : "") + (entry.rules ? " The rules: " + entry.rules + "." : "") : "") }));
    }));
  }

  /* Shows a list, or says plainly why it can't. A page that goes blank teaches nobody anything. */
  function show(list, own) {
    const fault = Watch.ledgerFault(list);
    el("fault").textContent = fault ? fault + " If you are in your own folder, run a sweep first. You can still use your own notices below." : "";
    ledger = fault ? { next: 1, entries: [] } : list;
    mine = own;
    rated = new Set();
    shown = "all";
    el("about").textContent = own ? "These are the notices you pasted. Nothing here is kept: reload the page and they're gone."
      : list && list.sample === true ? SAMPLE : fault ? "" : "This is your own list, as the last sweep left it. Ratings you give here aren't saved until you copy them.";
    el("ratings-row").hidden = own;
    el("copied").textContent = "";
    draw();
  }

  function sample() {
    profile = window.PROFILE;
    for (const id of ["sells", "want", "must", "never", "found", "request", "answer"]) el(id).value = "";
    for (const id of ["swept", "complaint"]) el(id).textContent = "";
    el("refused").replaceChildren();
    show(window.LEDGER, false);
  }

  el("copy-ratings").addEventListener("click", () => {
    // Only what was rated on this page, this time. Earlier ratings are already in the list.
    const ratings = ledger.entries.filter(entry => rated.has(entry.n)).map(entry => ({ n: entry.n, rating: entry.rating, note: entry.note }));
    if (!ratings.length) return void (el("copied").textContent = "You haven't rated anything yet.");
    el("copied").textContent = ratings.length + (ratings.length === 1 ? " rating" : " ratings") + ", in the form the command line reads.";
    copyText(JSON.stringify(ratings, null, 1), el("copy-ratings"), "Copy my ratings");
  });
  el("sweep").addEventListener("click", () => {
    const own = { sells: el("sells").value, want: list(el("want").value), must: list(el("must").value), never: list(el("never").value),
      regions: [], maxValue: null, minDays: 0, readAbove: 8, maxPerRun: 5000 };
    try {
      const pasted = Watch.parsePasted(el("found").value, "Pasted");
      const result = Watch.sweep(pasted.found, null, own, Watch.today());
      if (!result.ledger.entries.length) throw new Error("No notice was found. Each one starts with a line like === Buyer | Title | 2027-02-01");
      profile = own;
      show(result.ledger, true);
      el("request").value = result.count.fresh ? Watch.promptFor(profile, ledger) : "";
      if (pasted.unread.length) result.notes.push(pasted.unread.length + (pasted.unread.length === 1 ? " line" : " lines") + " starting with === couldn't be read as the start of a notice: " + pasted.unread.slice(0, 5).join(" / "));
      if (result.repeats.length) result.notes.push("Repeats: " + result.repeats.slice(0, 10).map(repeat => repeat.buyer + ", " + repeat.title + " (same as notice " + repeat.of + ")").join("; ") + ".");
      el("swept").textContent = result.count.found + " found, " + result.count.repeats + (result.count.repeats === 1 ? " repeat, " : " repeats, ") + result.count.dropped + " dropped by your rules, "
        + result.count.fresh + " to read. " + result.notes.join(" ");
      el("complaint").textContent = "";
      el("refused").replaceChildren();
      // The last batch's answer would fit this batch's numbers and be recorded against the wrong notices.
      el("answer").value = "";
    } catch (error) {
      el("complaint").textContent = error.message;
    }
  });
  el("copy-request").addEventListener("click", () => {
    if (el("request").value) copyText(el("request").value, el("copy-request"), "Copy the request");
  });
  el("record").addEventListener("click", () => {
    if (!el("request").value) return void (el("complaint").textContent = "Sort your notices first, so this page knows which ones were sent to be read.");
    const result = Watch.recordVerdicts(el("answer").value, ledger);
    ledger = result.ledger;
    el("complaint").textContent = result.recorded ? "" : "No verdict in that answer could be used.";
    el("refused").replaceChildren(...result.refused.map(item => make("li", {}, make("b", { textContent: "Refused: " }), (item.n === null ? "" : "notice " + item.n + ", ") + item.why)));
    draw();
    if (result.recorded) el("short-head").scrollIntoView({ behavior: "smooth" });
  });
  el("reset").addEventListener("click", sample);
  sample();
})();
