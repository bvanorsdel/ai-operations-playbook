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
  const TAG = /(^|\s)#[\p{L}\p{N}_-]+/gu;
  const ISSUE = /^[A-Za-z]\w*-\d+$/;

  const stamp = day => Date.parse(day + "T00:00:00Z");
  const isDate = day => typeof day === "string" && /^\d{4}-\d{2}-\d{2}$/.test(day) && !isNaN(stamp(day)) && new Date(stamp(day)).toISOString().slice(0, 10) === day;
  const daysFrom = (start, end) => Math.round((stamp(end) - stamp(start)) / 86400000);
  const same = (a, b) => String(a).trim().toLowerCase() === String(b).trim().toLowerCase();
  const oneOf = words => words.join(", ").replace(/, ([\w-]+)$/, " or $1");
  const plain = thing => Boolean(thing) && typeof thing === "object" && !Array.isArray(thing);

  /* The date on this computer's own calendar. The clock's universal date is a day ahead every evening west of Greenwich. */
  function today(now = new Date()) {
    const two = n => String(n).padStart(2, "0");
    return now.getFullYear() + "-" + two(now.getMonth() + 1) + "-" + two(now.getDate());
  }

  /* Text in, cards out. Every line that isn't blank ends up in a card, in the opening rules, or in stray. None is dropped. */
  function parse(text) {
    const board = { rules: [], sections: [], stray: [] };
    let section = null, card = null;
    String(text).replace(/^\uFEFF/, "").replace(/\r\n?/g, "\n").split("\n").forEach((raw, index) => {
      const line = raw.trimEnd(), at = index + 1;
      if (!line.trim()) return;
      let found = /^##(?!#)\s*(\S.*)$/.exec(line);
      if (found) {
        section = { name: found[1].replace(/\s*#+$/, "").trim(), cards: [] };
        board.sections.push(section);
        card = null;
        return;
      }
      // Above the first heading, only the file's title and its quoted rules belong. A card up there would never be shown.
      if (!section && /^(# |>)/.test(line)) return void board.rules.push(line);
      if (section && (found = BOX.exec(line))) {
        const bold = /^\*\*(.+?)\*\*(.*)$/.exec(found[2]);
        const words = bold ? bold[1] + " " + bold[2] : found[2];
        const tags = (words.match(TAG) || []).map(tag => tag.trim().slice(1));
        card = { line: at, section: section.name, ticked: found[1] !== " ", title: words.replace(TAG, " ").replace(/\s+/g, " ").trim(),
          tags, fields: {}, subtasks: [], other: [] };
        section.cards.push(card);
        return;
      }
      if (card && /^\s/.test(line)) {
        const body = line.trim();
        if ((found = BOX.exec(body))) return void card.subtasks.push({ ticked: found[1] !== " ", text: found[2].trim() });
        found = /^- ([a-z]+): *(.*)$/.exec(body);
        if (found && FIELDS.includes(found[1]) && !(found[1] in card.fields)) return void (card.fields[found[1]] = found[2].trim());
        return void card.other.push({ line: at, text: body, repeats: Boolean(found && FIELDS.includes(found[1])) });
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
    if (f.owner && !OWNERS.includes(f.owner)) out.push("owner must be " + oneOf(OWNERS));
    if (f.status && !STATUSES.includes(f.status)) out.push("status must be " + oneOf(STATUSES));
    for (const name of ["due", "done"]) if (f[name] && !isDate(f[name])) out.push(name + " must be a date like 2027-01-31");
    if (f.next && f.next.length > MAX_NEXT) out.push("next is longer than " + MAX_NEXT + " characters");
    if (f.issue && !ISSUE.test(f.issue)) out.push("issue must be one id like TP-12");
    for (const extra of card.other)
      out.push("line " + extra.line + (extra.repeats ? " repeats a line this card already has: " : " isn't a line this board knows: ") + extra.text);
    return out;
  }

  /* Why a tracker file can't be used, or "" when it can. No file at all is fine: null means none was given. */
  function trackerFault(tracker) {
    if (tracker === null || tracker === undefined) return "";
    if (!plain(tracker) || !plain(tracker.issues)) return "The tracker file needs an \"issues\" part that gives one state for each issue id.";
    if (!Object.values(tracker.issues).every(state => typeof state === "string")) return "Every state in the tracker file must be text, such as \"In review\".";
    if (!Array.isArray(tracker.closed) || !tracker.closed.every(word => typeof word === "string"))
      return "The tracker file needs a \"closed\" list of the states that mean finished, such as [\"Done\"].";
    return "";
  }

  /* The whole check: the file's own problems, then the file against the tracker, then the dates.
     tracker is { exported: "2027-01-14", closed: ["Done", ...], issues: { "TP-12": "In review", ... } } or null. */
  function check(board, tracker, day) {
    if (!isDate(day)) throw new Error("The date must look like 2027-01-31.");
    const fault = trackerFault(tracker);
    if (fault) throw new Error(fault);
    const cards = board.sections.flatMap(section => section.cards);
    const loose = board.stray.map(line => ({ line: line.line, text: "this line belongs to no card: " + line.text }));
    const notices = [];
    const states = new Map();
    if (!tracker) notices.push("No tracker file was given, so nothing was compared with it.");
    else {
      for (const [id, state] of Object.entries(tracker.issues)) states.set(id.trim().toLowerCase(), state);
      if (!isDate(tracker.exported)) notices.push("The tracker file doesn't say when it was exported.");
      else if (daysFrom(tracker.exported, day) > STALE_DAYS) notices.push("The tracker file is " + daysFrom(tracker.exported, day) + " days old.");
      else if (daysFrom(tracker.exported, day) < 0) notices.push("The tracker file is dated after the day being shown.");
    }

    const open = {};
    for (const card of cards) {
      const f = card.fields, flags = [];
      for (const text of formatProblems(card)) flags.push({ kind: "problem", text });
      if (f.issue && ISSUE.test(f.issue)) {
        const key = f.issue.toLowerCase();
        if (!card.ticked) {
          if (open[key]) flags.push({ kind: "problem", text: "shares issue " + f.issue + " with \"" + open[key].title + "\"" });
          else open[key] = card;
        }
        if (tracker) {
          const state = states.has(key) ? states.get(key) : null;
          const shut = state !== null && tracker.closed.some(word => same(word, state));
          if (state === null) flags.push({ kind: "tracker", text: f.issue + " isn't in the tracker file" });
          else if (shut && !card.ticked) flags.push({ kind: "tracker", text: "the tracker says " + state + ", and this is still open" });
          else if (!shut && card.ticked) flags.push({ kind: "tracker", text: "ticked here, and the tracker still says " + state });
          card.tracker = state;
        }
      }
      if (!card.ticked && isDate(f.due)) {
        const left = daysFrom(day, f.due);
        if (left < 0) flags.push({ kind: "late", text: "overdue by " + -left + (left === -1 ? " day" : " days") });
        else if (left <= 1) flags.push({ kind: "soon", text: left ? "due tomorrow" : "due today" });
      }
      card.flags = flags;
      card.needsPerson = !card.ticked && (f.owner === "person" || f.owner === "joint");
      card.agentCanRun = !card.ticked && f.owner === "agent" && f.status !== "blocked";
      // A blocked card is offered to nobody, so the page has no prompt for it either.
      card.promptable = !card.ticked && (f.owner === "agent" || f.owner === "joint") && f.status !== "blocked";
    }
    const count = kind => cards.reduce((sum, card) => sum + card.flags.filter(flag => flag.kind === kind).length, 0);
    return { cards, loose, notices, problems: count("problem") + loose.length, mismatches: count("tracker") };
  }

  /* The ways of looking at the cards. The page's buttons and the command line's first line both count with these. */
  const VIEWS = [
    ["all", "All open work", card => !card.ticked],
    ["person", "Needs a person", card => card.needsPerson],
    ["agent", "An agent can run", card => card.agentCanRun],
    ["flag", "Has a flag", card => card.flags.length > 0],
    ["done", "Done", card => card.ticked],
  ];
  const counts = cards => Object.fromEntries(VIEWS.map(([id, , test]) => [id, cards.filter(test).length]));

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

  const api = { parse, check, prompt, today, trackerFault, counts, VIEWS, OWNERS, STATUSES, FIELDS, NEEDED, MAX_NEXT };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.Board = api;
})(typeof window === "object" ? window : globalThis);
