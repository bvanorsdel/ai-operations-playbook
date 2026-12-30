"use strict";
/* The form, the table and the list of what to look at. It reads the boxes on the page and nothing else,
   and it never saves or sends anything. What counts as a blank, and what the page points at, is decided
   in worksheet.js, where it is tested. */
(() => {
  const el = id => document.getElementById(id);
  const make = (tag, props = {}, ...kids) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...kids);
    return node;
  };
  const WHO = { person: "A person", rule: "A fixed rule", ai: "An AI" };
  const STARTS = [["sales", "Example: research before a sales call"], ["intake", "Example: a client's documents"], ["", "A blank one"]];
  // edited: the form holds work that a start button would replace. waiting: the text box holds text the form hasn't read.
  let sheet = Worksheet.blankSheet(), edited = false, waiting = false, drawn = "";

  const say = text => (el("status").textContent = text);

  function cell(text) {
    const typed = String(text || "").trim();
    return make("td", { className: Worksheet.isBlank(text) ? "blank" : "", textContent: typed || "blank" });
  }

  /* Everything below the form: the worksheet as a table, what to look at, and the same worksheet as text. */
  function drawResults() {
    el("sheet-title").textContent = sheet.title || "Untitled process";
    el("sheet-purpose").textContent = sheet.purpose ? "For: " + sheet.purpose : "";
    el("sheet-notes").replaceChildren(...sheet.notes.map(note => make("li", { textContent: note })));
    el("rows").replaceChildren(...sheet.steps.map((step, index) => make("tr", {},
      make("td", { textContent: String(index + 1) }), cell(step.what),
      make("td", {}, make("span", { className: "chip " + (step.by || "unsaid"), textContent: WHO[step.by] || "Not said" })),
      cell(step.check), cell(step.stop))));
    const points = Worksheet.review(sheet).map(point => point.text), count = Worksheet.summary(sheet);
    const now = [count, ...points].join("\n");
    // A screen reader reads this part aloud when it changes, so it is left alone when it hasn't.
    if (now !== drawn) {
      drawn = now;
      el("summary").textContent = count;
      el("points").replaceChildren(...points.map(text => make("li", { textContent: text })));
      el("clean").textContent = points.length ? "" : "Nothing is blank where this page looks. It can't tell whether a check is a good one.";
    }
    // Text that was pasted in and not yet read is never written over.
    if (!waiting) el("text").value = Worksheet.write(sheet);
  }

  function changed() {
    edited = true;
    el("shown").textContent = "Your worksheet.";
    drawResults();
  }

  function box(label, value, change) {
    const input = make("textarea", { rows: 2, value, spellcheck: false });
    input.setAttribute("aria-label", label);
    input.addEventListener("input", () => { change(input.value); changed(); });
    return input;
  }

  function field(name, control) {
    return make("label", {}, make("span", { textContent: name }), control);
  }

  /* Redrawn only when a step is added, moved or removed, so that typing never loses its place. */
  function drawForm(focus) {
    el("title").value = sheet.title;
    el("purpose").value = sheet.purpose;
    el("notes-box").value = sheet.notes.join("\n");
    el("steps").replaceChildren(...sheet.steps.map((step, index) => {
      const n = index + 1;
      const who = make("select", {}, make("option", { value: "", textContent: "Choose one" }),
        ...Worksheet.DOERS.map(doer => make("option", { value: doer, textContent: WHO[doer] })));
      who.value = step.by;
      who.setAttribute("aria-label", "Step " + n + ": who does it");
      who.addEventListener("change", () => { step.by = who.value; changed(); });
      const what = box("Step " + n + ": what happens", step.what, value => (step.what = value));
      const move = (label, to) => {
        const button = make("button", { type: "button", textContent: label, disabled: to < 0 || to >= sheet.steps.length });
        button.addEventListener("click", () => {
          sheet.steps.splice(to, 0, sheet.steps.splice(index, 1)[0]);
          drawForm(to);
          changed();
        });
        return button;
      };
      const remove = make("button", { type: "button", textContent: "Remove" });
      remove.addEventListener("click", () => {
        sheet.steps.splice(index, 1);
        drawForm(Math.min(index, sheet.steps.length - 1));
        changed();
      });
      // Redrawing replaces the box that was in use. Give the keyboard its place back.
      if (index === focus) setTimeout(() => what.focus());
      return make("li", {}, make("h3", { textContent: "Step " + n }), field("What happens", what), field("Who does it", who),
        field("What checks it", box("Step " + n + ": what checks it", step.check, value => (step.check = value))),
        field("When it stops", box("Step " + n + ": when it stops", step.stop, value => (step.stop = value))),
        make("p", { className: "moves" }, move("Move up", index - 1), move("Move down", index + 1), remove));
    }));
    el("add").disabled = sheet.steps.length >= Worksheet.MAX_STEPS;
    if (!sheet.steps.length) setTimeout(() => el("add").focus());
  }

  /* Shows a worksheet, and lists any line of the text that couldn't be read. Nothing is dropped without saying so. */
  function show(text, label) {
    sheet = Worksheet.parse(text);
    if (!text) sheet.steps = [Worksheet.newStep(), Worksheet.newStep(), Worksheet.newStep()];
    el("unread").replaceChildren(...sheet.stray.map(line => make("li", { textContent: "Line " + line.line + " wasn't read, because " + line.why + ": " + line.text })));
    el("shown").textContent = label;
    edited = waiting = false;
    say("");
    drawForm();
    drawResults();
  }

  /* Asked before anything typed is thrown away: edits in the form, or text in the box that the form hasn't read. */
  const mayReplace = keepsText => !(edited || (waiting && !keepsText)) || window.confirm("This replaces what you've typed. Go on?");

  el("starts").replaceChildren(...STARTS.map(([key, label]) => {
    const button = make("button", { type: "button", textContent: label });
    button.addEventListener("click", () => { if (mayReplace(false)) show(key ? EXAMPLES[key] : "", label + "."); });
    return button;
  }));
  el("title").addEventListener("input", () => { sheet.title = el("title").value; changed(); });
  el("purpose").addEventListener("input", () => { sheet.purpose = el("purpose").value; changed(); });
  el("notes-box").addEventListener("input", () => {
    sheet.notes = el("notes-box").value.split("\n").map(line => line.trim()).filter(Boolean);
    changed();
  });
  el("add").addEventListener("click", () => {
    sheet.steps.push(Worksheet.newStep());
    drawForm(sheet.steps.length - 1);
    changed();
  });
  el("text").addEventListener("input", () => {
    waiting = true;
    say("The box holds text the form hasn't read. Typing in the form won't change the box until you read it in, or show the form's text again.");
  });
  el("read").addEventListener("click", () => {
    const text = el("text").value;
    if (!text.trim()) return void say("There's no text in the box to read.");
    if (!mayReplace(true)) return;
    show(text, "Your worksheet.");
    edited = true;
  });
  el("fresh").addEventListener("click", () => {
    if (waiting && !window.confirm("This replaces the text in the box with the form's text. Go on?")) return;
    waiting = false;
    say("");
    drawResults();
  });
  el("copy").addEventListener("click", () => {
    const done = () => say("Copied.");
    const byHand = () => { el("text").focus(); el("text").select(); say("Press Ctrl+C, or Cmd+C on a Mac, to copy."); };
    if (navigator.clipboard) navigator.clipboard.writeText(el("text").value).then(done, byHand);
    else byHand();
  });
  el("print").addEventListener("click", () => window.print());
  show(EXAMPLES.sales, STARTS[0][1] + ".");
})();
