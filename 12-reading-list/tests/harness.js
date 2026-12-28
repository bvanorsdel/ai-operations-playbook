"use strict";
/* Lets the Python tests call reader.js: one request on standard input, one answer on standard output. */
const Reader = require("../reader.js");
let input = "";
process.stdin.on("data", chunk => (input += chunk));
process.stdin.on("end", () => {
  const { fn, args } = JSON.parse(input);
  let out;
  try {
    if (fn === "clean") out = args.map(Reader.clean);
    else if (fn === "split") out = Reader.split(args[0]);
    else if (fn === "prepare") {
      const started = Date.now();
      const prepared = Reader.prepare(args[0]);
      out = { links: prepared.links, issues: prepared.issues.map(issue => ({ name: issue.name, text: issue.text })), took: Date.now() - started };
    } else if (fn === "prompt") out = Reader.promptFor(Reader.prepare(args[0]), args[1] || []);
    else if (fn === "check") {
      const started = Date.now();
      out = Reader.check(args[1], Reader.prepare(args[0]), args[2] || []);
      out.took = Date.now() - started;
    } else if (fn === "publish") out = Reader.publish(args[0], args[1], args[2]);
    else if (fn === "recent") out = Reader.recentTitles(args[0], args[1]);
    else if (fn === "store") out = Reader.storeFault(args[0]);
    else if (fn === "today") out = Reader.today(new Date(args[0]));
    else if (fn === "rules") out = Reader.RULES;
    else throw new Error("unknown request " + fn);
  } catch (error) {
    out = { error: error.message };
  }
  process.stdout.write(JSON.stringify(out));
});
