"use strict";
/* Lets the Python tests call worksheet.js: one request on standard input, one answer on standard output. */
const Worksheet = require("../worksheet.js");
let input = "";
process.stdin.on("data", chunk => (input += chunk));
process.stdin.on("end", () => {
  const { fn, args } = JSON.parse(input);
  let out;
  try {
    if (fn === "read") {
      const sheet = Worksheet.parse(args[0]);
      out = { sheet, notes: Worksheet.review(sheet).map(note => note.text), summary: Worksheet.summary(sheet),
        counts: Worksheet.counts(sheet), text: Worksheet.write(sheet) };
    } else if (fn === "write") out = Worksheet.write(args[0]);
    else if (fn === "review") out = Worksheet.review(args[0]).map(note => note.text);
    else throw new Error("unknown request " + fn);
  } catch (error) {
    out = { error: error.message };
  }
  process.stdout.write(JSON.stringify(out));
});
