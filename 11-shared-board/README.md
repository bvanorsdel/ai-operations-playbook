# One board for people and AI agents

**For:** anyone whose work is split between themselves and AI agents. No code to read, and nothing to install.

**[Open the board](https://bvanorsdel.github.io/ai-operations-playbook/11-shared-board/index.html)**. It shows a made-up business. You can paste your own task file into it.

## The problem

My work was spread across departments. Some of it I did. Some an AI agent did, and some an agent did with me approving the result. The issue tracker held every small item, and it couldn't tell me each morning what needed me, what an agent could get on with, and what came next.

## What I decided, and why

- **One plain text file is the board.** A person and an AI agent can both read and edit a text file, and its history shows who changed what. The page is only a way of looking at it.
- **Every card says who must act.** A person, an agent, or "joint", which means an agent does the work and a person approves it. That one line is what lets me ask for "what needs me" and "what an agent can run".
- **The tracker informs, and never decides.** When the tracker says an issue is finished and the card is still open, the board flags it. It never ticks the box. A person closes a card, with proof that the thing works.
- **The page only reads.** It can't change your file, so it can't damage it.
- **Nothing you paste leaves the page.** The page has no code that sends or saves anything, and it carries a rule, which the browser enforces, that blocks its scripts from connecting anywhere.

## How it works

| File | What it does |
|---|---|
| [TASKS.md](TASKS.md) | The sample task file. Its opening lines are the rules for anyone who edits it, person or AI |
| [tracker.json](tracker.json) | What the issue tracker says: a date, the states that mean closed, and one state for each issue |
| [board.js](board.js) | Reads the file into cards and says what's wrong. About 170 lines |
| [index.html](index.html), [page.js](page.js), [board.css](board.css) | The page. It needs a browser and nothing else. [sample.js](sample.js) is the two sample files in a form the page can load |
| [check.js](check.js) | The same check from the command line, for an agent to run before it says it has finished |

A card looks like this:

```
- [ ] **Draft replies to this week's delivery complaints** #support
  - owner: agent
  - status: in-progress
  - goal: Nobody waits more than a day for a first answer
  - next: Write drafts only, and leave refunds to a person
  - issue: TP-40
```

Every open card needs `owner`, `status`, `goal` and `next`. `goal` says what the work is for, in words a customer would recognize. `next` is one sentence.

### What the board flags

| Flag | Means |
|---|---|
| Fix | The card breaks the file's own rules: a missing line, a word that isn't allowed, a ticked card that isn't under Done, two open cards on one issue. Or a line belongs to no card, such as a card typed as `- []` |
| Check | The card and the tracker disagree, or the card names an issue the tracker file doesn't have |
| Late, Soon | The due date has passed, or is today or tomorrow |
| Note | Something about the comparison itself: no tracker file, or one that is old or undated |

A line the board doesn't understand is never dropped. It's kept, and listed under Fix. That includes a card typed wrongly, which would otherwise disappear and leave the file looking clean.

### Run the check

This needs [Node](https://nodejs.org). Run it inside this folder.

```
node check.js TASKS.md tracker.json --today 2027-01-15
```

```
11 cards, 9 open. 5 need a person. 3 an agent can run.
  SOON  line 12, Send the January allergy guide to subscribers: due tomorrow
  LATE  line 20, Fix the label printer jam on line two: overdue by 3 days
  SOON  line 29, Answer the vet clinic's wholesale question: due today
  CHECK line 45, Draft replies to this week's delivery complaints: the tracker says Done, and this is still open
  CHECK line 52, Compare three courier quotes for chilled delivery: TP-47 isn't in the tracker file
  FIX   line 78, Add salmon and sweet potato to the menu: line 84 isn't a line this board knows: - priority: high
  CHECK line 92, Publish the holiday delivery dates: ticked here, and the tracker still says In review
1 to fix in the file, 3 to check against the tracker.
```

The sample has at least one of each kind of flag on purpose. The check ends with status 0 when the file is clean, 1 when there is anything to fix or check, and 2 when it couldn't check at all, such as a file with no cards in it. So you can tell an agent to run it and settle what it finds before it reports.

Leave out `--today` to use today's date, and leave out the tracker file to check the task file by itself.

## What it changed

My own file holds 101 cards in six columns. It was saved to its history 589 times between September 8 and December 27, 2026, mostly by AI agents updating a card as they finished a piece of work.

I haven't measured whether it saves me time.

## What I'd do differently

My own page also edits the file, and it saves the whole file each time. If an agent changes the file at the same moment, one of the two changes can be lost. This version only reads, and I'd build the next one the same way: edit the text, look at the board.

On my own board the tracker line grew into a running note on some cards, and then the check stopped working for them. Here the issue id and the notes are separate lines.

Ticking a card on my own board doesn't move it to Done. Here a ticked card anywhere else is flagged.

## What this can't do

- **It doesn't edit.** You change the text file, in any editor, or an agent does.
- **It can't tell whether a card is true.** A card can be ticked, dated and under Done, and the work can still be broken. The rule about proof is for the people and agents who use the file.
- **It knows the tracker only through the file you give it.** If that file is old, so is the comparison. The board says so when the file is more than two days old. My own board asks Linear, my issue tracker, directly, and that needs a key. This one reads a file, so it needs no key and no connection.
- **It remembers nothing.** Reload the page and a pasted file is gone.
- **The promise that nothing leaves rests on two things.** The browser's rule blocks the page's scripts from connecting in the background and blocks forms. It doesn't stop a page from moving you to another address, so the rest rests on the code: a test checks that the scripts contain no ordinary way to send, save or leave. That test reads the code as text, and someone set on hiding something could get past it.
- **No test opens a browser.** The tests cover how the file is read and checked, and the command line. How the page draws was checked by hand.
- **The prompt it copies is a start.** It carries the card's goal and next step and a rule to stop before anything that can't be undone. Whether an agent obeys is up to the agent and to whatever limits you've set around it. The card's words go into the prompt as they are, so read it before you use one from a file you didn't write. A blocked card gets no prompt.
