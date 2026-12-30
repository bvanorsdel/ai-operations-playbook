"use strict";
/* Reads a process worksheet from text, writes one back as text, and says which boxes are blank.
   The same file runs in a browser and under Node. It only handles text it is handed:
   nothing in here opens a file, writes one, or reaches the network. */
(function (root) {
  const DOERS = ["person", "rule", "ai"];
  const NAMES = { person: "a person", rule: "a fixed rule", ai: "an AI" };
  // Maps, so that a word such as "constructor" is never taken for one of these.
  const KEYS = new Map([["done by", "by"], ["checked by", "check"], ["stops when", "stop"]]);
  // What people write for each of the three. Anything else is reported, and never guessed at.
  const SAID = new Map([["person", "person"], ["a person", "person"], ["people", "person"], ["rule", "rule"], ["a rule", "rule"],
    ["fixed rule", "rule"], ["a fixed rule", "rule"], ["code", "rule"], ["ai", "ai"], ["an ai", "ai"]]);
  // Words that fill a box without saying anything.
  const EMPTY = ["", "-", "none", "nothing", "n/a", "na", "nobody", "no one", "?", "tbd"];
  const MAX_STEPS = 100;

  const flat = text => String(text == null ? "" : text).replace(/\s+/g, " ").trim();
  const isBlank = text => EMPTY.includes(flat(text).toLowerCase().replace(/\.$/, ""));
  const newStep = () => ({ what: "", by: "", check: "", stop: "" });
  const blankSheet = () => ({ title: "", purpose: "", notes: [], steps: [], stray: [] });

  /* Every line ends up somewhere: in the title, the purpose, a note, a step, or the list of lines it couldn't read. */
  function parse(text) {
    const sheet = blankSheet(), seen = new Set();
    let current = null, line = 0;
    for (const raw of String(text == null ? "" : text).replace(/^\uFEFF/, "").split(/\r\n|\r|\n/)) {
      line += 1;
      const row = raw.trim();
      if (!row) continue;
      const stray = why => sheet.stray.push({ line, text: row, why });
      if (row.startsWith("##") && row[2] !== "#") {
        current = null;
        if (sheet.steps.length >= MAX_STEPS) { stray("this worksheet stops at " + MAX_STEPS + " steps"); continue; }
        current = newStep();
        seen.clear();
        current.what = flat(row.slice(2).replace(/^\s*\d+\s*[.)](?=\s|$)/, ""));
        sheet.steps.push(current);
      } else if (row.startsWith("#") && row[1] !== "#") {
        if (sheet.title || sheet.steps.length) stray("the title has to be the first line, and there is one title");
        else sheet.title = flat(row.slice(1));
      } else if (row.startsWith(">")) {
        if (sheet.steps.length) stray("a note has to come before the first step");
        else sheet.notes.push(flat(row.slice(1)));
      } else {
        const body = row.replace(/^-\s*/, ""), at = body.indexOf(":");
        const key = at < 0 ? "" : body.slice(0, at).trim().toLowerCase();
        const value = at < 0 ? "" : flat(body.slice(at + 1));
        const field = KEYS.get(key);
        if (key === "for" && !sheet.steps.length) {
          if (sheet.purpose) stray("there is already a line that says what the process is for");
          else sheet.purpose = value;
        } else if (field && current) {
          const who = SAID.get(value.toLowerCase());
          if (seen.has(field)) stray("this step already has a “" + key + "” line");
          else if (field === "by" && value && !who) stray("“done by” takes person, rule or ai");
          else {
            seen.add(field);
            current[field] = field === "by" ? who || "" : value;
          }
        } else stray(field ? "this line belongs under a step" : "it isn't a line this worksheet knows");
      }
    }
    return sheet;
  }

  /* One line for each thing, so that what is typed in one box can never turn into another step. */
  function write(sheet) {
    const row = (label, value) => (value ? "- " + label + ": " + value : "- " + label + ":");
    const lines = [("# " + flat(sheet.title)).trim(), ""];
    if (flat(sheet.purpose)) lines.push("for: " + flat(sheet.purpose), "");
    const notes = (sheet.notes || []).map(flat).filter(Boolean);
    if (notes.length) lines.push(...notes.map(note => "> " + note), "");
    (sheet.steps || []).forEach((step, index) => {
      lines.push(("## " + (index + 1) + ". " + flat(step.what)).trim(), row("done by", DOERS.includes(step.by) ? step.by : ""),
        row("checked by", flat(step.check)), row("stops when", flat(step.stop)), "");
    });
    return lines.join("\n").replace(/\n+$/, "") + "\n";
  }

  function counts(sheet) {
    const count = { steps: sheet.steps.length, person: 0, rule: 0, ai: 0, unsaid: 0 };
    for (const step of sheet.steps) count[DOERS.includes(step.by) ? step.by : "unsaid"] += 1;
    return count;
  }

  function summary(sheet) {
    const count = counts(sheet);
    if (!count.steps) return "No steps yet.";
    const parts = DOERS.map(doer => count[doer] + " by " + NAMES[doer]);
    if (count.unsaid) parts.push(count.unsaid + " not said");
    return count.steps + (count.steps === 1 ? " step: " : " steps: ") + parts.join(", ") + ".";
  }

  /* These only look for blanks, and for an AI with nothing after it. They can't tell whether a check is a good one. */
  function review(sheet) {
    const notes = [], steps = sheet.steps, last = steps.length;
    const add = (step, text) => notes.push({ step, text });
    if (!last) return [{ step: 0, text: "There are no steps yet. Write down what happens today, in order, before deciding who should do each one." }];
    const said = step => DOERS.includes(step.by);
    steps.forEach((step, index) => {
      const n = index + 1;
      if (isBlank(step.what) && !said(step) && isBlank(step.check) && isBlank(step.stop)) return add(n, "Step " + n + " is empty.");
      if (isBlank(step.what)) add(n, "Step " + n + " doesn't say what happens.");
      if (!said(step)) add(n, "Step " + n + " doesn't say who does it.");
      if (step.by !== "ai") return;
      if (isBlank(step.check)) add(n, "Step " + n + " is done by an AI, and nothing is named that checks it.");
      if (isBlank(step.stop)) add(n, "Step " + n + " is done by an AI, and it doesn't say when the AI stops.");
      if (n === last) add(n, "Step " + n + " is the last step and an AI does it, so no later step looks at what it produces.");
    });
    // These two wait until every step has an answer. Before that they would only repeat what is already listed.
    if (!steps.every(said)) return notes;
    if (!steps.some(step => step.by === "person")) add(0, "No step is done by a person. If that's what you want, say so in a note.");
    if (!steps.some(step => step.by === "ai") && steps.every(step => isBlank(step.stop))) add(0, "No step says when to stop.");
    return notes;
  }

  const api = { parse, write, review, summary, counts, isBlank, newStep, blankSheet, DOERS, NAMES, MAX_STEPS };
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.Worksheet = api;
})(typeof window === "object" ? window : globalThis);
