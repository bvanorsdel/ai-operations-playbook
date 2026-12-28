"use strict";
/* Lets the Python tests call board.js: one request on standard input, one answer on standard output. */
const Board = require("../board.js");
let input = "";
process.stdin.on("data", chunk => (input += chunk));
process.stdin.on("end", () => {
  const { fn, args } = JSON.parse(input);
  let out;
  if (fn === "check") {
    const board = Board.parse(args[0]);
    const result = Board.check(board, args[1], args[2]);
    out = { rules: board.rules, stray: board.stray, sections: board.sections.map(section => section.name), cards: result.cards,
      notices: result.notices, problems: result.problems, mismatches: result.mismatches };
  } else if (fn === "prompt") {
    const board = Board.parse(args[0]);
    Board.check(board, null, "2027-01-15");
    out = board.sections.flatMap(section => section.cards).map(Board.prompt);
  } else throw new Error("unknown request " + fn);
  process.stdout.write(JSON.stringify(out));
});
