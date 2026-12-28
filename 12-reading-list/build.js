"use strict";
/* Runs the reading list from the command line. It reads and writes files in this folder.
   It never calls an AI: you carry the request to one and bring the answer back, by hand or with a pipe.

     node build.js prompt sample/issues                              prints the request for the AI
     node build.js add sample/issues answer.json --date 2027-01-15   checks the answer and adds the day
     node build.js sample                                            rebuilds stories.js from the sample files

   It ends with status 0 when it did what was asked, 1 when no story in the answer passed, and 2 when it couldn't run. */
const fs = require("fs");
const path = require("path");
const Reader = require("./reader.js");

const USE = "Use: node build.js prompt FOLDER | add FOLDER ANSWER.json [--date 2027-01-15] | sample";
const args = process.argv.slice(2);
const STORE = path.join(__dirname, "stories.js");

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

/* Every .txt file in the folder is one newsletter. Its first line, after "# ", is its name. */
function issuesIn(folder) {
  let names;
  try {
    names = fs.readdirSync(folder).filter(name => /\.txt$/i.test(name)).sort();
  } catch (error) {
    fail("Can't open the folder " + folder + ".");
  }
  if (!names.length) fail("There are no .txt files in " + folder + ".");
  return names.map(file => {
    const text = read(path.join(folder, file)).replace(/\r\n?/g, "\n");
    const first = /^# +(.+)(?:\n|$)/.exec(text);
    return { name: first ? first[1].trim() : file.replace(/\.txt$/i, ""), text: first ? text.slice(first[0].length) : text };
  });
}

/* A list that isn't ours is never treated as empty. That would let the next save wipe it out. */
function loadStore(file) {
  if (!fs.existsSync(file)) return { days: [] };
  const found = /^window\.STORIES = (\{[\s\S]*\});\s*$/.exec(read(file));
  let store = null;
  try {
    store = JSON.parse(found[1]);
  } catch (error) { /* Falls through to the same refusal as a list in the wrong shape. */ }
  if (Reader.storeFault(store)) fail(file + " isn't a list this program wrote. Move it away to start a new one.");
  return store;
}

/* Written beside the real file and then renamed, so a run that stops halfway leaves the old list whole. */
function saveStore(file, store) {
  fs.writeFileSync(file + ".part", "window.STORIES = " + JSON.stringify(store, null, 1) + ";\n");
  fs.renameSync(file + ".part", file);
}

/* Checks one answer and saves the longer list. With nothing kept, nothing is saved. */
function add(store, folder, answerFile, date) {
  let result, next;
  try {
    const prepared = Reader.prepare(issuesIn(folder));
    result = Reader.check(read(answerFile), prepared, Reader.recentTitles(store, date));
    next = Reader.publish(store, result.stories, date);
    console.log(date + ": " + prepared.issues.length + " newsletters, " + prepared.links.length + " links.");
  } catch (error) {
    fail(error.message);
  }
  console.log(result.stories.length + " stories kept, " + result.stories.filter(story => story.pick).length + " marked to read first.");
  for (const story of result.thrown) console.log("  THROWN AWAY  " + story.title + ": " + story.why);
  for (const note of result.notes) console.log("  NOTE  " + note);
  if (!result.stories.length) {
    console.log("Nothing was added to the list.");
    process.exit(1);
  }
  saveStore(STORE, next);
}

const dateAt = args.indexOf("--date");
const date = dateAt < 0 ? Reader.today() : args[dateAt + 1] || "";
const words = args.filter((word, i) => !(dateAt >= 0 && (i === dateAt || i === dateAt + 1)));

if (words[0] === "prompt" && words.length === 2) {
  if (!Reader.isDate(date)) fail("The date must look like 2027-01-31.");
  try {
    process.stdout.write(Reader.promptFor(Reader.prepare(issuesIn(words[1])), Reader.recentTitles(loadStore(STORE), date)));
  } catch (error) {
    fail(error.message);
  }
} else if (words[0] === "add" && words.length === 3) {
  add(loadStore(STORE), words[1], words[2], date);
} else if (words[0] === "sample" && words.length === 1) {
  const sample = name => path.join(__dirname, "sample", name);
  let earlier;
  try {
    earlier = JSON.parse(read(sample("earlier.json")));
  } catch (error) {
    fail("sample/earlier.json can't be read.");
  }
  add(earlier, sample("issues"), sample("answer.json"), "2027-01-15");
} else if (words.includes("--help") || words.includes("-h")) {
  console.log(USE);
} else {
  fail(USE);
}
