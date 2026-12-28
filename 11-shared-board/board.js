"use strict";
/* Reads a task file into cards and says what is wrong with it. The same file runs in a browser and under Node.
   It only reads text it is handed: nothing in here opens a file, writes one, or reaches the network. */
(function (root) {
  const OWNERS = ["person", "agent", "joint"];
  const STATUSES = ["not-started", "in-progress", "blocked"];
  const FIELDS = ["owner", "status", "due", "done", "goal", "next", "issue", "notes"];
  const NEEDED = ["owner", "status", "goal", "next"];
  const MAX_NEXT = 200, STALE_DAYS = 2;
  const BOX = /^- \[( |x|X)\] +(\S.*)$/;

  const stamp = day => Date.parse(day + "T00:00:00Z");
  const isDate = day => /^\d{4}-\d{2}-\d{2}$/.test(day) && !isNaN(stamp(day)) && new Date(stamp(day)).toISOString().slice(0, 10) === day;
  const daysFrom = (start, end) => Math.round((stamp(end) - stamp(start)) / 86400000);
  const same = (a, b) => String(a).trim().toLowerCase() === String(b).trim().toLowerCase();

  /* Text in, cards out. A line this doesn't understand is kept and reported, never dropped. */
  function parse(text) {
    const board = { rules: [], sections: [], stray: [] };
    let section = null, card = null;
    String(text).replace(/\r\n?/g, "\n").split("\n").forEach((raw, index) => {
      const line = raw.replace(/\s+$/, ""), at = index + 1;
      if (!line.trim()) return;
      let found = /^## +(\S.*)$/.exec(line);
      if (found) {
        section = { name: found[1].trim(), cards: [] };
        board.sections.push(section);
        card = null;
        return;
      }
      if (!section) return void board.rules.push(line);
      if ((found = BOX.exec(line))) {
        const bold = /^\*\*(.+?)\*\*(.*)$/.exec(found[2]);
        const rest = bold ? bold[2] : found[2];
        const tags = (rest.match(/(^|\s)#[\w-]+/g) || []).map(tag => tag.trim().slice(1));
        const title = (bold ? bold[1] : rest.replace(/(^|\s)#[\w-]+/g, " ")).replace(/\s+/g, " ").trim();
        card = { line: at, section: section.name, ticked: found[1] !== " ", title, tags, fields: {}, subtasks: [], other: [] };
        section.cards.push(card);
        return;
      }
      if (card && /^\s/.test(line)) {
        const body = line.trim();
        if ((found = BOX.exec(body))) return void card.subtasks.push({ ticked: found[1] !== " ", text: found[2].trim() });
        found = /^- ([a-z]+): *(.*)$/.exec(body);
        if (found && FIELDS.includes(found[1]) && !(found[1] in card.fields)) return void (card.fields[found[1]] = found[2].trim());
        return void card.other.push({ line: at, text: body });
      }
      card = null;
      board.stray.push({ line: at, text: line });
    });
    return board;
  }

  /* What is wrong with one card's own lines. */
  function formatProblems(card) {
    const f = card.fields, out = [];
    const done = /^done$/i.test(card.section);
    if (card.ticked !== done) out.push(card.ticked ? "ticked, but not under Done" : "under Done, but not ticked");
    if (card.ticked) {
      if (!f.done) out.push("ticked with no done date");
    } else {
      const missing = NEEDED.filter(name => !f[name]);
      if (missing.length) out.push("missing " + missing.join(", "));
    }
    if (f.owner && !OWNERS.includes(f.owner)) out.push("owner must be " + OWNERS.join(", ").replace(/, (\w+)$/, " or $1"));
    if (f.status && !STATUSES.includes(f.status)) out.push("status must be " + STATUSES.join(", ").replace(/, ([\w-]+)$/, " or $1"));
    for (const name of ["due", "done"]) if (f[name] && !isDate(f[name])) out.push(name + " must be a date like 2027-01-31");
    if (f.next && f.next.length > MAX_NEXT) out.push("next is longer than " + MAX_NEXT + " characters");
    if (f.issue && !/^[A-Za-z][\w]*-\d+$/.test(f.issue)) out.push("issue must be one id like TP-12");
    for (const extra of card.other) out.push("line " + extra.line + " isn't a field this board knows: " + extra.text);
    return out;
  }

  /* The whole check: the file's own problems, then the file against the tracker, then the dates.
     tracker is { exported: "2027-01-14", closed: ["Done", ...], issues: { "TP-12": "In review", ... } } or null. */
  function check(board, tracker, today) {
    if (!isDate(today)) throw new Error("today must be a date like 2027-01-31");
    const cards = board.sections.flatMap(section => section.cards);
    const notices = board.stray.map(line => "Line " + line.line + " belongs to no card: " + line.text);
    const usable = tracker && typeof tracker === "object" && tracker.issues && typeof tracker.issues === "object";
    const closed = usable && Array.isArray(tracker.closed) ? tracker.closed : [];
    if (!usable) notices.push("No tracker file was given, so nothing was compared with it.");
    else if (!isDate(tracker.exported)) notices.push("The tracker file doesn't say when it was exported.");
    else if (daysFrom(tracker.exported, today) > STALE_DAYS) notices.push("The tracker file is " + daysFrom(tracker.exported, today) + " days old.");

    const seen = {};
    for (const card of cards) {
      const f = card.fields, flags = [];
      for (const text of formatProblems(card)) flags.push({ kind: "problem", text });
      if (f.issue) {
        const key = f.issue.toUpperCase();
        if (seen[key] && !card.ticked && !seen[key].ticked) flags.push({ kind: "problem", text: "shares issue " + f.issue + " with \"" + seen[key].title + "\"" });
        seen[key] = seen[key] || card;
        if (usable) {
          const name = Object.keys(tracker.issues).find(id => same(id, f.issue));
          const state = name === undefined ? null : String(tracker.issues[name]);
          const shut = state !== null && closed.some(word => same(word, state));
          if (state === null) flags.push({ kind: "tracker", text: f.issue + " isn't in the tracker file" });
          else if (shut && !card.ticked) flags.push({ kind: "tracker", text: "the tracker says " + state + ", and this is still open" });
          else if (!shut && card.ticked) flags.push({ kind: "tracker", text: "ticked here, and the tracker still says " + state });
          card.tracker = state;
        }
      }
      if (!card.ticked && isDate(f.due || "")) {
        const left = daysFrom(today, f.due);
        if (left < 0) flags.push({ kind: "late", text: "overdue by " + -left + (left === -1 ? " day" : " days") });
        else if (left <= 1) flags.push({ kind: "soon", text: left ? "due tomorrow" : "due today" });
      }
      card.flags = flags;
      card.needsPerson = !card.ticked && (f.owner === "person" || f.owner === "joint");
      card.agentCanRun = !card.ticked && f.owner === "agent" && f.status !== "blocked";
    }
    const count = kind => cards.reduce((sum, card) => sum + card.flags.filter(flag => flag.kind === kind).length, 0);
    return { cards, notices, problems: count("problem"), mismatches: count("tracker") };
  }

  /* What to hand an AI agent to start one card. */
  function prompt(card) {
    const f = card.fields, lines = ["Work on this card from the task file: " + card.title + "."];
    if (f.goal) lines.push("Goal: " + f.goal);
    if (f.next) lines.push("Next step: " + f.next);
    if (f.issue) lines.push("Tracker issue: " + f.issue);
    lines.push(f.owner === "joint"
      ? "A person must approve the result. Stop and ask before anything that can't be undone."
      : "Stop and ask before anything that can't be undone.");
    lines.push("When you finish, update this card in the task file: change its next line, and tick it only with proof that it works.");
    return lines.join("\n");
  }

  const api = { parse, check, prompt, OWNERS, STATUSES, FIELDS, NEEDED, MAX_NEXT };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.Board = api;
})(typeof window === "object" ? window : globalThis);
