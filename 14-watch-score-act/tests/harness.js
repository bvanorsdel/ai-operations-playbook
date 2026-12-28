"use strict";
/* Lets the Python tests call watch.js: one request on standard input, one answer on standard output. */
const Watch = require("../watch.js");
let input = "";
process.stdin.on("data", chunk => (input += chunk));
process.stdin.on("end", () => {
  const { fn, args } = JSON.parse(input);
  let out;
  try {
    const started = Date.now();
    if (fn === "sweep") out = Watch.sweep(args[0], args[1], args[2], args[3]);
    else if (fn === "prompt") out = Watch.promptFor(args[0], args[1]);
    else if (fn === "verdicts") out = Watch.recordVerdicts(args[0], args[1]);
    else if (fn === "rate") out = Watch.rate(args[0], args[1]);
    else if (fn === "mark") out = Watch.mark(args[0], args[1], args[2]);
    else if (fn === "draft") out = Watch.draftPrompt(args[0], args[1]);
    else if (fn === "parse") out = Watch.parsePasted(args[0], args[1]);
    else if (fn === "key") out = args.map(pair => Watch.matchKey(pair[0], pair[1]));
    else if (fn === "faults") out = [Watch.profileFault(args[0]), Watch.ledgerFault(args[1])];
    else if (fn === "counts") out = Watch.counts(args[0]);
    else if (fn === "today") out = Watch.today(new Date(args[0]));
    else if (fn === "words") out = { statuses: Watch.STATUSES, verdicts: Watch.VERDICTS, byHand: Watch.BY_HAND, limits: Watch.LIMITS };
    else throw new Error("unknown request " + fn);
    if (out && typeof out === "object" && !Array.isArray(out)) out.took = Date.now() - started;
  } catch (error) {
    out = { error: error.message };
  }
  process.stdout.write(JSON.stringify(out));
});
