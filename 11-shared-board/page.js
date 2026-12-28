"use strict";
/* Draws what board.js found. It reads the boxes on the page and nothing else, and it never saves or sends anything.
   What counts as "needs a person" or "an agent can run" is decided in board.js, where it is tested. */
(() => {
  const el = id => document.getElementById(id);
  const make = (tag, props = {}, ...kids) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...kids);
    return node;
  };
  const OWNER = { person: "A person", agent: "An agent", joint: "An agent, then a person" };
  const FLAG = { problem: "Fix", tracker: "Check", late: "Late", soon: "Soon" };
  let shown = "all", result = null, sections = [];

  function chip(text, kind) {
    return make("span", { className: "chip " + (kind || ""), textContent: text });
  }

  function drawCard(card) {
    const f = card.fields, box = make("article", { className: "card" + (card.ticked ? " ticked" : "") });
    box.append(make("h3", { textContent: card.title }));
    const chips = make("p", { className: "chips" });
    if (f.owner) chips.append(chip(OWNER[f.owner] || f.owner, "owner-" + f.owner));
    if (f.status) chips.append(chip(f.status.replace("-", " "), f.status));
    if (f.due && !card.ticked) chips.append(chip("due " + f.due));
    if (f.done) chips.append(chip("done " + f.done));
    if (f.issue) chips.append(chip(f.issue + (card.tracker ? ": " + card.tracker : "")));
    for (const tag of card.tags) chips.append(chip("#" + tag, "tag"));
    box.append(chips);
    if (f.goal) box.append(make("p", {}, make("b", { textContent: "For: " }), f.goal));
    if (f.next) box.append(make("p", {}, make("b", { textContent: "Next: " }), f.next));
    if (f.notes) box.append(make("p", { className: "notes", textContent: f.notes }));
    if (card.subtasks.length) {
      const list = make("ul", { className: "subtasks" });
      for (const task of card.subtasks) list.append(make("li", { className: task.ticked ? "ticked" : "", textContent: (task.ticked ? "Done: " : "To do: ") + task.text }));
      box.append(list);
    }
    if (card.flags.length) {
      const list = make("ul", { className: "flags" });
      for (const flag of card.flags) list.append(make("li", { className: flag.kind }, make("b", { textContent: FLAG[flag.kind] + ": " }), flag.text));
      box.append(list);
    }
    if (card.promptable) {
      const button = make("button", { type: "button", textContent: "Copy a prompt for an agent" });
      button.addEventListener("click", () => {
        const done = () => { button.textContent = "Copied"; setTimeout(() => (button.textContent = "Copy a prompt for an agent"), 1500); };
        const text = Board.prompt(card);
        if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => window.prompt("Copy this:", text));
        else window.prompt("Copy this:", text);
      });
      box.append(button);
    }
    return box;
  }

  function draw(focus) {
    const count = Board.counts(result.cards);
    const keep = Board.VIEWS.find(view => view[0] === shown)[2];
    el("filters").replaceChildren(...Board.VIEWS.map(([id, label]) => {
      const button = make("button", { type: "button", textContent: label + " (" + count[id] + ")" });
      button.setAttribute("aria-pressed", String(id === shown));
      button.addEventListener("click", () => { shown = id; draw(id); });
      // Redrawing replaces the button that was pressed. Give the keyboard its place back.
      if (id === focus) setTimeout(() => button.focus());
      return button;
    }));
    el("columns").replaceChildren(...sections.map(section => {
      const cards = section.cards.filter(keep);
      const column = make("section", { className: "column" }, make("h2", { textContent: section.name + " (" + cards.length + ")" }));
      column.append(...cards.map(drawCard));
      if (!cards.length) column.append(make("p", { className: "empty", textContent: "Nothing here." }));
      return column;
    }));
    el("summary").textContent = result.problems + " to fix in the file, " + result.mismatches + " to check against the tracker.";
    el("notices").replaceChildren(
      ...result.loose.map(line => make("li", { className: "problem" }, make("b", { textContent: "Fix: " }), "line " + line.line + ", " + line.text)),
      ...result.notices.map(text => make("li", { textContent: text })));
  }

  /* Returns "" when the board was drawn, or what to tell the person when it couldn't be. */
  function load(tasks, tracker, day, label) {
    const board = Board.parse(tasks);
    if (!board.sections.length) return "The task file needs at least one heading that starts with ##.";
    try {
      result = Board.check(board, tracker, day);
    } catch (error) {
      return error.message;
    }
    sections = board.sections;
    shown = "all";
    el("asof").textContent = label + ", as of " + day + ".";
    draw();
    return "";
  }

  function sample() {
    el("tasks").value = SAMPLE.tasks;
    el("tracker").value = JSON.stringify(SAMPLE.tracker, null, 1);
    el("today").value = SAMPLE.today;
    el("complaint").textContent = load(SAMPLE.tasks, SAMPLE.tracker, SAMPLE.today, "The sample file");
  }

  el("show").addEventListener("click", () => {
    let tracker = null;
    const text = el("tracker").value.trim();
    try {
      if (text) tracker = JSON.parse(text);
    } catch (error) {
      return void (el("complaint").textContent = "The tracker box isn't in the format this page reads. Empty it to see the board without it.");
    }
    if (text && tracker === null) return void (el("complaint").textContent = Board.trackerFault(0));
    const complaint = load(el("tasks").value, tracker, el("today").value || Board.today(), "Your file");
    el("complaint").textContent = complaint;
    if (!complaint) el("columns").scrollIntoView({ behavior: "smooth" });
  });
  el("reset").addEventListener("click", sample);
  sample();
})();
