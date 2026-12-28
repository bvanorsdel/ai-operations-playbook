# Tools that run the factory

These tools do the work, check it and tell me when I'm needed. None of them depend on what you're building.

| Job | Tool | What the AI may do |
|---|---|---|
| Doing the work | Claude Code | Write and test changes on a separate copy |
| Remembering what was decided | Linear | Read, create and update tasks. Closing one takes proof |
| Finding things | CodeGraph, Context7 | Read only |
| Checking the work | Codex, Gemini, Semgrep, gitleaks, Playwright | Run them and fix what they find |
| Keeping and shipping the work | GitHub, Blacksmith | Propose a change. A person approves it |
| Raising the alarm | Better Stack, ntfy | Send a signal, never private details |

## Claude Code: doing the work

[Claude Code](https://code.claude.com/docs) is the AI agent that writes the software. Out of the box it's a capable assistant. Three features turned it into something I could rely on:

- **Skills** are written procedures it follows for a kind of job, such as answering review comments. [Here's one you can copy](../01-when-ai-should-ask/skill/decision-rights/SKILL.md), and [five more for building](../06-factory-line/).
- **Hooks** are small scripts that run every time it tries to do something. They enforce the rules that matter most. [Seven examples are here](../02-guardrails/).
- **Parallel sessions** let several agents work at once, each on its own copy, so they can't overwrite each other.

**Worth it when** the work repeats often enough to be worth writing down.

## Linear: remembering what was decided

Every piece of work starts as a task in [Linear](https://linear.app). The task number goes into the name of the change, and Linear links the two by itself. Months later I can see what changed, why, and who decided.

Two rules make it more than a to-do list. If the AI can't read a task's description, it doesn't start, because an agent once built the wrong fix from a task it hadn't read. And a task closes only when there's proof that the change works in the real product.

**Watch for:** mentioning a finished task in the title of a new change can reopen it.

**Worth it when** more than one agent, or more than one day, is involved. An AI starts each session without remembering the last one, so the record has to live somewhere else.

## CodeGraph and Context7: finding things

[CodeGraph](https://github.com/colbymchenry/codegraph) keeps a map of the code, so an agent can ask what depends on a piece before changing it. [Context7](https://context7.com) looks up current documentation for the outside software we use. An AI's memory of a product can be out of date, and it won't always tell you.

**Worth it when** the AI spends more time searching than working, or keeps using instructions that no longer apply.

## Codex, Gemini, Semgrep, gitleaks and Playwright: checking the work

I don't review code line by line, so the checking has to come from something other than the author.

- **Codex**, from OpenAI, reviews a change before it's proposed and again each time it's updated.
- **Gemini**, from Google, does one security review when a change is proposed.
- **Semgrep** looks for known security mistakes.
- **gitleaks** looks for passwords and keys that shouldn't be there.
- **Playwright** opens the product in a real browser and clicks through it the way a customer would.

The two AI reviewers follow [the same written contract](../03-ai-reviewing-ai/reviewer-contract.md), and the outcome of each finding is recorded. [The results are in example 3](../03-ai-reviewing-ai/). They reflect how I set up each reviewer, for one product, so please don't read them as a ranking.

**Worth it when** you can't check the work yourself. If you only add one, choose a reviewer made by a different company from the one that did the work.

## GitHub and Blacksmith: keeping and shipping the work

[GitHub](https://github.com) holds the code and is where a person says yes. The main copy is locked: nothing gets in without passing the required checks, and that includes anything I do myself. A rule that the owner can skip gets skipped.

[Blacksmith](https://www.blacksmith.sh) supplies the computers that run the main tests. They used to run on my own machine, and most of the failures came from that machine being busy, with nothing wrong in the code. False alarms are expensive when agents act on them.

**Worth it when** an AI can change something that people depend on. This is the first lock I'd put in place.

## Better Stack and ntfy: raising the alarm

Most monitoring tells you when something breaks. It can't tell you that the monitoring itself has stopped. [Better Stack](https://betterstack.com) handles that for me by expecting a regular "all is well" signal from my checks. If the signal reports a problem, or simply doesn't arrive, I get an email. I had those emails rewritten in plain language with the first step marked, because I'm the one who has to act on them.

[ntfy](https://ntfy.sh) sends a push to my phone when an agent has been waiting for me, or when something serious happens. It's a public service, so a message never includes customer details or the text of the question.

**Worth it when** agents work while you're away from your desk. In [one early run](../notes/how-a-change-ships.md), about half of the 14 hours went to waiting for me.
