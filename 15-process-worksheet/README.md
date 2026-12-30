# A worksheet for turning a process into steps

**For:** anyone deciding which parts of a job to hand to an AI. No code to read, and nothing to install.

**[Open the worksheet](https://bvanorsdel.github.io/ai-operations-playbook/15-process-worksheet/index.html)**. It opens on a filled-in example. You can start a blank one and write your own.

## The problem

When someone asks whether AI could do a job, the honest answer is usually "some of it". A job is a run of steps. Some need a person's judgment, some should give the same answer every time, and some suit an AI. Until the steps are written down, there's nothing to decide.

I did this for [my own product](../13-process-to-product/). I wrote the job down as steps first, and for each step asked who should do it: plain code, an AI, or a person. This page is a form for doing the same thing.

## What I decided, and why

- **Write down what happens today, before changing anything.** One step per line, in order.
- **Every step gets one of three answers for who does it.** A person, a fixed rule, or an AI. A fixed rule is anything that gives the same answer every time: a formula, a setting in a system, a few lines of code.
- **If a fixed rule can do a step, I don't give it to an AI.** In [my own set-up](../02-guardrails/), one cost rule was followed 27% of the time as a written note, and 99% of the time once a short script enforced it.
- **Every AI step names what checks it.** [The author of the work shouldn't be the only one checking it](../03-ai-reviewing-ai/). The check can be a rule, a second AI or a person.
- **Every AI step says when it stops.** That means what it's allowed to do, and what ends its turn. The AI that does my product's research can only search the web and read pages, and a time limit ends a run that wanders.
- **Somewhere, a person decides.** If no step is a person's, the page says so. That may be what you want, as long as you chose it.
- **The page only points at blanks.** It can't tell whether a check is a good one. That part is still yours.
- **Nothing you type leaves the page.** The page has no code that sends or saves anything, and it carries a rule, which the browser enforces, that blocks its scripts from connecting anywhere in the background.

## How it works

| File | What it does |
|---|---|
| [index.html](index.html), [page.js](page.js), [page.css](page.css) | The page: a form, the worksheet as a table, and a list of what to look at. It needs a browser and nothing else |
| [worksheet.js](worksheet.js) | Reads a worksheet from text, writes one back, and lists the blanks. About 120 lines |
| [examples/](examples/) | Two filled-in worksheets, as plain text. [examples.js](examples.js) is the same two in a form the page can load |

A worksheet is also plain text, so you can keep one in a file and an AI assistant can read it. A step looks like this:

```
## 4. Research the prospect and write the briefing, in one call
- done by: ai
- checked by: Steps 5 and 6
- stops when: It can only search the web and read pages, and a time limit ends a run that wanders
```

The file starts with a `# ` line for the name of the process and a `for:` line for what it's for. `done by` takes `person`, `rule` or `ai`. A line that starts with `>` before the first step is a note of your own, such as what the worksheet is based on. The page writes this text for you to copy, and reads it back when you paste it in.

A line the page doesn't understand is never dropped. It's listed above the form, with its line number.

### What the page points at

| It says | When |
|---|---|
| Step 3 is empty | Nothing is filled in for the step |
| Step 3 doesn't say what happens | The step has no description |
| Step 3 doesn't say who does it | Nobody is chosen |
| Step 3 is done by an AI, and nothing is named that checks it | An AI step with an empty "what checks it" |
| Step 3 is done by an AI, and it doesn't say when the AI stops | An AI step with an empty "when it stops" |
| Step 3 is the last step and an AI does it, so no later step looks at what it produces | The last line of the worksheet is an AI's |
| No step is done by a person | Every step has an answer, and each is a rule's or an AI's |
| No step says when to stop | Every step has an answer, none is an AI's, and every "when it stops" is empty |

A word that says nothing, such as "none" or "n/a", counts as empty.

### The two examples

**Research before a sales call** ([as text](examples/sales-research.md)). This is my product as it runs today, written onto the worksheet afterwards. The page counts it as:

```
12 steps: 4 by a person, 6 by a fixed rule, 2 by an AI.
```

It points at two things:

```
Step 6 is done by an AI, and nothing is named that checks it.
Step 6 is done by an AI, and it doesn't say when the AI stops.
```

Step 6 is a second AI reading the briefing against its sources. I left both boxes empty because I had nothing true to put in them. My write-up of the product names no check on that second read. It does say that if the step fails to run, the briefing still goes out, with the labels from step 5. [Both limits are on the product's page](../13-process-to-product/#what-this-doesnt-show), along with one this worksheet doesn't show: if the new research fails twice on an order, that order falls back to the older version.

The product's own page has ten steps. Here its seventh is two lines, one for the rule that holds a briefing and one for the person who decides it. Sending the message, which the product never does, has a line of its own. Step 9 is counted as a rule's, and one AI rewrite happens inside it.

**A client's documents** ([as text](examples/document-intake.md)). This is the order of work from [Teaching a team](../10-teaching-a-team/). I wrote it in December 2026 from that example's one-page sheet, so the worksheet is newer than the teaching.

```
7 steps: 5 by a person, 0 by a fixed rule, 2 by an AI.
```

The page points at nothing in it. No step in that process is done by a fixed rule, so every check is an analyst's.

## What it changed

I haven't used this page with a team. I wrote it in December 2026, so there's no result to report.

The method is older than the page. My product's steps were decided this way, one at a time, and [what that changed is on its own page](../13-process-to-product/).

## What I'd do differently

I'd use a form like this from the start. I wrote the product's steps down first, and its first version still had a step for everything. A page that asked me to name a check and a stopping point for each step might have shown that sooner. I can't know that it would have.

## What this can't do

- **It can't tell whether a check is a good one.** "The same AI reads it again" fills the box as well as "a person reads it" does. The page only looks at whether a box is empty.
- **It doesn't follow step numbers.** If a box says "Step 4" and you move or remove a step, the box still says "Step 4". Read those boxes again after you reorder.
- **It doesn't know your process.** A step you left out is invisible to it.
- **It doesn't say who should do a step.** You decide that. The page writes your answer down.
- **It remembers nothing.** Reload the page and what you typed is gone. Copy the text first.
- **Each box holds one line.** A line break typed in a box becomes a space when the worksheet is written as text.
- **It stops at 100 steps.** Lines after that are listed as not read.
- **Your browser may send what you type to its own spell checker.** The page turns spell checking off in its boxes. A browser or an add-on can still be set to ignore that.
- **The promise that nothing leaves rests on two things.** The browser's rule blocks the page's scripts from connecting in the background and blocks forms. It doesn't stop a page from moving you to another address, so the rest rests on the code: a test checks that the scripts contain no ordinary way to send, save or leave. That test reads the code as text, and someone set on hiding something could get past it.
- **No test opens a browser.** The tests cover how the text is read, written and checked. How the page draws was checked by hand.
