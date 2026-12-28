"use strict";
/* Runs watch, score, act from the command line. It reads and writes files in this folder.
   It never fetches a source and never calls an AI: you bring the notices and the AI's answer, by hand or with a pipe.

     node run.js sweep FOLDER PROFILE.json [--today 2027-01-15]   lists what is new, drops repeats, scores the rest
     node run.js prompt PROFILE.json                              prints the request for the AI that reads them
     node run.js read ANSWER.json                                 records the AI's verdicts
     node run.js rate RATINGS.json                                records a person's ratings
     node run.js draft PROFILE.json NUMBER                        prints the request for a draft reply
     node run.js mark NUMBER drafted|submitted|won|lost           records what a person did
     node run.js status                                           prints the list of everything seen
     node run.js sample                                           rebuilds ledger.js from the sample files, up to the AI's verdicts

   It ends with status 0 when it did what was asked, 1 when nothing was recorded, and 2 when it couldn't run. */
const fs = require("fs");
const path = require("path");
const Watch = require("./watch.js");

const USE = "Use: node run.js sweep FOLDER PROFILE.json [--today DATE] | prompt PROFILE.json | read ANSWER.json | rate RATINGS.json | draft PROFILE.json NUMBER | mark NUMBER STATUS | status | sample";
const STORE = path.join(__dirname, "ledger.js");
const args = process.argv.slice(2);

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

function readJson(file, what) {
  try {
    return JSON.parse(read(file));
  } catch (error) {
    fail(file + " isn't " + what + " this program can read.");
  }
}

function profileFrom(file) {
  const profile = readJson(file, "a profile");
  if (Watch.profileFault(profile)) fail(Watch.profileFault(profile));
  return profile;
}

/* Every .json file in the folder is one source: { "source": "Its name", "postings": [ ... ] }. */
function foundIn(folder) {
  let names;
  try {
    names = fs.readdirSync(folder).filter(name => /\.json$/i.test(name)).sort();
  } catch (error) {
    fail("Can't open the folder " + folder + ".");
  }
  if (!names.length) fail("There are no .json files in " + folder + ".");
  return names.flatMap(name => {
    const file = readJson(path.join(folder, name), "a source file");
    if (!file || typeof file !== "object" || !Array.isArray(file.postings)) fail(name + " needs a \"postings\" list.");
    const source = typeof file.source === "string" && file.source.trim() ? file.source : name.replace(/\.json$/i, "");
    return file.postings.map(posting => Object.assign({}, posting && typeof posting === "object" ? posting : {}, { source }));
  });
}

/* A list that isn't ours is never treated as empty. That would let the next save wipe it out. */
function loadLedger(mustExist) {
  if (!fs.existsSync(STORE)) {
    if (mustExist) fail("There is no list yet. Run a sweep first.");
    return null;
  }
  const found = /^window\.LEDGER = (\{[\s\S]*\});\s*$/.exec(read(STORE));
  let ledger = null;
  try {
    ledger = JSON.parse(found[1]);
  } catch (error) { /* Falls through to the same refusal as a list in the wrong shape. */ }
  if (Watch.ledgerFault(ledger)) fail(STORE + " isn't a list this program wrote. Move it away to start a new one.");
  return ledger;
}

/* Written beside the real file and then renamed, so a run that stops halfway leaves the old list whole. */
function save(ledger) {
  fs.writeFileSync(STORE + ".part", "window.LEDGER = " + JSON.stringify(ledger, null, 1) + ";\n");
  fs.renameSync(STORE + ".part", STORE);
}

/* The page needs the profile to word a draft request, so the one last swept with is kept beside the list. */
function saveProfile(profile) {
  fs.writeFileSync(path.join(__dirname, "profile.js"), "window.PROFILE = " + JSON.stringify(profile, null, 1) + ";\n");
}

const line = entry => "n" + entry.n + " " + entry.buyer + ", " + entry.title;
const plural = (n, word) => n + " " + word + (n === 1 ? "" : "s");

function sweep(ledger, folder, profile, day) {
  const found = foundIn(folder);
  let result;
  try {
    result = Watch.sweep(found, ledger, profile, day);
  } catch (error) {
    fail(error.message);
  }
  const before = new Set((ledger ? ledger.entries : []).map(entry => entry.n));
  const waited = new Set((ledger ? ledger.entries : []).filter(entry => entry.status === "waiting").map(entry => entry.n));
  console.log(day + ": " + plural(result.count.found, "notice") + " found. " + plural(result.count.repeats, "repeat") + ". "
    + result.count.dropped + " dropped by the rules. " + result.count.fresh + " to read.");
  for (const entry of result.ledger.entries) {
    if (before.has(entry.n) && !waited.has(entry.n)) continue;
    const label = { unread: "TO READ", waiting: "WAITING", dropped: "DROPPED" }[entry.status];
    console.log("  " + label + "  " + line(entry) + ": " + entry.reason);
  }
  for (const note of result.notes) console.log("  NOTE  " + note);
  return result.ledger;
}

function recordVerdicts(ledger, text) {
  const result = Watch.recordVerdicts(text, ledger);
  console.log(plural(result.recorded, "verdict") + " recorded. " + result.unread + " still unread.");
  for (const entry of result.ledger.entries) if (result.done.includes(entry.n)) console.log("  " + entry.verdict.toUpperCase() + "  " + line(entry) + ": " + entry.reason);
  for (const item of result.refused) console.log("  REFUSED  " + (item.n === null ? "an item" : "n" + item.n) + ": " + item.why);
  return result;
}

function recordRatings(ledger, ratings) {
  let result;
  try {
    result = Watch.rate(ledger, ratings);
  } catch (error) {
    fail(error.message);
  }
  console.log(plural(result.recorded, "rating") + " recorded.");
  for (const entry of result.ledger.entries) if (result.done.includes(entry.n)) console.log("  " + (entry.status === "to draft" ? "DRAFT " : "PASSED") + "  " + line(entry) + ": rated " + entry.rating);
  for (const item of result.refused) console.log("  REFUSED  " + (item.n === null ? "an item" : "n" + item.n) + ": " + item.why);
  return result;
}

const at = args.indexOf("--today");
const day = at < 0 ? Watch.today() : args[at + 1] || "";
const words = args.filter((word, i) => !(at >= 0 && (i === at || i === at + 1)));
const [command, first, second] = words;

if (args.includes("--help") || args.includes("-h")) {
  console.log(USE);
} else if (command === "sweep" && words.length === 3) {
  const profile = profileFrom(second);
  save(sweep(loadLedger(false), first, profile, day));
  saveProfile(profile);
} else if (command === "prompt" && words.length === 2) {
  process.stdout.write(Watch.promptFor(profileFrom(first), loadLedger(true)) + "\n");
} else if (command === "read" && words.length === 2) {
  const result = recordVerdicts(loadLedger(true), read(first));
  if (!result.recorded) process.exit(1);
  save(result.ledger);
} else if (command === "rate" && words.length === 2) {
  const result = recordRatings(loadLedger(true), readJson(first, "a list of ratings"));
  if (!result.recorded) process.exit(1);
  save(result.ledger);
} else if (command === "draft" && words.length === 3) {
  const ledger = loadLedger(true), entry = ledger.entries.find(found => String(found.n) === second);
  try {
    process.stdout.write(Watch.draftPrompt(profileFrom(first), entry) + "\n");
  } catch (error) {
    fail(error.message);
  }
} else if (command === "mark" && words.length === 3) {
  try {
    save(Watch.mark(loadLedger(true), Number(first), second));
  } catch (error) {
    fail(error.message);
  }
  console.log("Notice " + first + " is now " + second + ".");
} else if (command === "status" && words.length === 1) {
  const ledger = loadLedger(true), count = Watch.counts(ledger);
  console.log(Watch.STATUSES.filter(status => count[status]).map(status => count[status] + " " + status).join(", ") + ".");
  for (const entry of ledger.entries) console.log("  " + entry.status.toUpperCase() + "  " + line(entry) + (entry.reason ? ": " + entry.reason : ""));
} else if (command === "sample" && words.length === 1) {
  const sample = name => path.join(__dirname, "sample", name);
  const profile = profileFrom(sample("profile.json"));
  save(recordVerdicts(sweep(null, sample("found"), profile, "2027-01-15"), read(sample("answer.json"))).ledger);
  saveProfile(profile);
} else {
  fail(USE);
}
