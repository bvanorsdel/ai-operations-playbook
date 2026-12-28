"use strict";
/* Checks a task file from the command line, so a person or an AI agent can run it before saying "done".

     node check.js TASKS.md tracker.json --today 2027-01-15
     node check.js --sample          rewrites sample.js from TASKS.md and tracker.json

   It ends with status 1 when the file has a problem or disagrees with the tracker. */
const fs = require("fs");
const path = require("path");
const Board = require("./board.js");

const here = name => path.join(__dirname, name);
const args = process.argv.slice(2);
const SAMPLE_DAY = "2027-01-15";

function fail(message) {
  console.error(message);
  process.exit(2);
}

function read(file) {
  try {
    return fs.readFileSync(file, "utf8");
  } catch (error) {
    fail("Can't read " + file + ".");
  }
}

function readTracker(file) {
  try {
    return JSON.parse(read(file));
  } catch (error) {
    fail(file + " isn't a tracker file this can read.");
  }
}

if (args[0] === "--sample") {
  const sample = { today: SAMPLE_DAY, tasks: read(here("TASKS.md")).replace(/\r\n?/g, "\n"), tracker: readTracker(here("tracker.json")) };
  fs.writeFileSync(here("sample.js"), "window.SAMPLE = " + JSON.stringify(sample, null, 1) + ";\n");
  console.log("sample.js written.");
  process.exit(0);
}

const at = args.indexOf("--today");
const today = at < 0 ? new Date().toISOString().slice(0, 10) : args[at + 1];
const files = args.filter((word, i) => !(at >= 0 && (i === at || i === at + 1)));
if (!files.length || files.length > 2) fail("Use: node check.js TASKS.md [tracker.json] [--today 2027-01-15]");

let result;
try {
  result = Board.check(Board.parse(read(files[0])), files[1] ? readTracker(files[1]) : null, today || "");
} catch (error) {
  fail(error.message);
}
const open = result.cards.filter(card => !card.ticked);
console.log(result.cards.length + " cards, " + open.length + " open. "
  + open.filter(card => card.needsPerson).length + " need a person. "
  + open.filter(card => card.agentCanRun).length + " an agent can run.");
for (const card of result.cards)
  for (const flag of card.flags)
    console.log("  " + ({ problem: "FIX  ", tracker: "CHECK", late: "LATE ", soon: "SOON " })[flag.kind] + " line " + card.line + ", " + card.title + ": " + flag.text);
for (const notice of result.notices) console.log("  NOTE  " + notice);
console.log(result.problems + " to fix in the file, " + result.mismatches + " to check against the tracker.");
process.exit(result.problems || result.mismatches ? 1 : 0);
