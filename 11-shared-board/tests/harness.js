"use strict";
/* Lets the Python tests call board.js: one request on standard input, one answer on standard output. */
const Board = require("../board.js");
let input = "";
process.stdin.on("data", chunk => (input += chunk));
process.stdin.on("end", () => {
  const { fn, args } = JSON.parse(input);
  let out;
  try {
    if (fn === "check") {
      const board = Board.parse(args[0]);
      const result = Board.check(board, args[1], args[2]);
      out = { rules: board.rules, stray: board.stray, sections: board.sections.map(section => section.name), cards: result.cards,
        loose: result.loose, notices: result.notices, problems: result.problems, mismatches: result.mismatches, counts: Board.counts(result.cards) };
    } else if (fn === "prompt") {
      const board = Board.parse(args[0]);
      Board.check(board, null, "2027-01-15");
      out = board.sections.flatMap(section => section.cards).map(Board.prompt);
    } else if (fn === "today") out = Board.today(new Date(args[0]));
    else throw new Error("unknown request " + fn);
  } catch (error) {
    out = { error: error.message };
  }
  process.stdout.write(JSON.stringify(out));
});
