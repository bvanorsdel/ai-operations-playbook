"use strict";
/* Draws what board.js found. It reads the two boxes on the page and nothing else, and it never saves or sends anything. */
(() => {
  const el = id => document.getElementById(id);
  const make = (tag, props = {}, ...kids) => {
    const node = Object.assign(document.createElement(tag), props);
    node.append(...kids);
    return node;
  };
  const FILTERS = [
    ["all", "All open work", card => !card.ticked],
    ["person", "Needs a person", card => card.needsPerson],
    ["agent", "An agent can run", card => card.agentCanRun],
    ["flag", "Has a flag", card => card.flags.length > 0],
    ["done", "Done", card => card.ticked],
  ];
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
    if (!card.ticked && (f.owner === "agent" || f.owner === "joint")) {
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

  function draw() {
    const keep = FILTERS.find(filter => filter[0] === shown)[2];
    el("filters").replaceChildren(...FILTERS.map(([id, label, test]) => {
      const button = make("button", { type: "button", textContent: label + " (" + result.cards.filter(test).length + ")" });
      button.setAttribute("aria-pressed", String(id === shown));
      button.addEventListener("click", () => { shown = id; draw(); });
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
    el("notices").replaceChildren(...result.notices.map(text => make("li", { textContent: text })));
  }

  function load(tasks, tracker, today, label) {
    const board = Board.parse(tasks);
    result = Board.check(board, tracker, today);
    sections = board.sections;
    el("asof").textContent = label + ", as of " + today + ".";
    draw();
  }

  function sample() {
    el("tasks").value = SAMPLE.tasks;
    el("tracker").value = JSON.stringify(SAMPLE.tracker, null, 1);
    el("today").value = SAMPLE.today;
    el("complaint").textContent = "";
    load(SAMPLE.tasks, SAMPLE.tracker, SAMPLE.today, "The sample file");
  }

  el("show").addEventListener("click", () => {
    let tracker = null;
    const text = el("tracker").value.trim(), today = el("today").value || new Date().toISOString().slice(0, 10);
    try {
      if (text) tracker = JSON.parse(text);
    } catch (error) {
      return void (el("complaint").textContent = "The tracker box isn't in the format this page reads. Empty it to see the board without it.");
    }
    if (!Board.parse(el("tasks").value).sections.length)
      return void (el("complaint").textContent = "The task file needs at least one heading that starts with ##.");
    el("complaint").textContent = "";
    shown = "all";
    load(el("tasks").value, tracker, today, "Your file");
    el("columns").scrollIntoView({ behavior: "smooth" });
  });
  el("reset").addEventListener("click", () => { shown = "all"; sample(); });
  sample();
})();
