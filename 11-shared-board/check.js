"use strict";
/* Checks a task file from the command line, so a person or an AI agent can run it before saying "done".

     node check.js TASKS.md tracker.json --today 2027-01-15
     node check.js --sample          rewrites sample.js from TASKS.md and tracker.json

   It ends with status 0 when the file is clean, 1 when the file has a problem or disagrees with the tracker,
   and 2 when it couldn't check at all. */
const fs = require("fs");
const path = require("path");
const Board = require("./board.js");

const USE = "Use: node check.js TASKS.md [tracker.json] [--today 2027-01-15]";
const here = name => path.join(__dirname, name);
const args = process.argv.slice(2);
const SAMPLE_DAY = "2027-01-15";

function fail(message) {
  console.error(message);
  process.exit(2);
}

/* Windows tools often save text as UTF-16, or as UTF-8 with a mark in front. Read all three. */
function read(file) {
  let bytes;
  try {
    bytes = fs.readFileSync(file);
  } catch (error) {
    fail("Can't read " + file + ".");
  }
  if (bytes[0] === 0xff && bytes[1] === 0xfe) return bytes.subarray(2).toString("utf16le");
  if (bytes[0] === 0xfe && bytes[1] === 0xff) return Buffer.from(bytes.subarray(2)).swap16().toString("utf16le");
  return bytes.toString("utf8").replace(/^\uFEFF/, "");
}

function readTracker(file) {
  let tracker;
  try {
    tracker = JSON.parse(read(file));
  } catch (error) {
    fail(file + " isn't a tracker file this can read.");
  }
  // To the check, null means no tracker was given. A file that says null was given, and can't be used.
  const fault = tracker === null ? Board.trackerFault(0) : Board.trackerFault(tracker);
  if (fault) fail(fault);
  return tracker;
}

if (args.includes("--help") || args.includes("-h")) {
  console.log(USE);
  process.exit(0);
}
if (args[0] === "--sample") {
  if (args.length > 1) fail("--sample takes nothing else.");
  const sample = { today: SAMPLE_DAY, tasks: read(here("TASKS.md")).replace(/\r\n?/g, "\n"), tracker: readTracker(here("tracker.json")) };
  fs.writeFileSync(here("sample.js"), "window.SAMPLE = " + JSON.stringify(sample, null, 1) + ";\n");
  console.log("sample.js written.");
  process.exit(0);
}

const at = args.indexOf("--today");
const day = at < 0 ? Board.today() : args[at + 1] || "";
const files = args.filter((word, i) => !(at >= 0 && (i === at || i === at + 1)));
if (!files.length || files.length > 2 || files.some(word => word.startsWith("--"))) fail(USE);

const board = Board.parse(read(files[0]));
if (!board.sections.some(section => section.cards.length) && !board.stray.length)
  fail(files[0] + " has no cards. A card is a line that starts with \"- [ ]\" under a heading that starts with \"##\".");
let result;
try {
  result = Board.check(board, files[1] ? readTracker(files[1]) : null, day);
} catch (error) {
  fail(error.message);
}
const count = Board.counts(result.cards);
console.log(result.cards.length + (result.cards.length === 1 ? " card, " : " cards, ") + count.all + " open. "
  + count.person + (count.person === 1 ? " needs" : " need") + " a person. " + count.agent + " an agent can run.");
const LABEL = { problem: "FIX  ", tracker: "CHECK", late: "LATE ", soon: "SOON " };
const lines = result.loose.map(line => [line.line, "  FIX   line " + line.line + ": " + line.text]);
for (const card of result.cards)
  for (const flag of card.flags) lines.push([card.line, "  " + LABEL[flag.kind] + " line " + card.line + ", " + card.title + ": " + flag.text]);
lines.sort((a, b) => a[0] - b[0]);
for (const line of lines) console.log(line[1]);
for (const notice of result.notices) console.log("  NOTE  " + notice);
console.log(result.problems + " to fix in the file, " + result.mismatches + " to check against the tracker.");
process.exit(result.problems || result.mismatches ? 1 : 0);
