# AI operations playbook

I help companies use AI for real work. This repo shows how I do it in my own business: the tools I build, and the controls that catch mistakes.

I'm Bill Van Orsdel, a product manager and builder. For 20 years I changed how sales, marketing and operations teams work, mostly through CRM programs, and trained the people who had to live with the change. Since 2022 I've done the same with AI. I trained client teams to use it, and then founded [SalesBriefAI](https://salesbriefai.com), a B2B software product that does the research a salesperson would otherwise do by hand before a call.

AI agents write, test and review that product's code, and a person stays at the controls. I decide what gets built and what reaches customers. People call this a dark software factory, after factories so automated that they run with the lights off. Mine keeps the lights on in [three places where a person decides](notes/how-a-change-ships.md).

This repo holds sixteen examples and a map. Fourteen examples come from that work, rewritten so other teams can use them. Two come from teaching a client's team. Each one starts with a problem and ends with what I would do differently.

**Short on time?** Read [the whole repo on one page](notes/on-one-page.md), or [ask your own assistant](#ask-your-own-assistant) about it. Five of the tools open in your browser with nothing to install: [a board for people and AI agents](https://bvanorsdel.github.io/ai-operations-playbook/11-shared-board/index.html), [a reading list made from several newsletters](https://bvanorsdel.github.io/ai-operations-playbook/12-reading-list/index.html), [a shortlist of tenders to rate](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/index.html), [a support inbox, replayed one message at a time](https://bvanorsdel.github.io/ai-operations-playbook/09-inbox-assistant/index.html) and [a worksheet for turning a process into steps](https://bvanorsdel.github.io/ai-operations-playbook/15-process-worksheet/index.html). There's more about me [on LinkedIn](https://www.linkedin.com/in/billvanorsdel).

## Two ways in

### If you lead a team

You don't need to read any code. Each of these opens with a business problem.

| Start here | The problem | What you can use |
|---|---|---|
| [One process, start to finish](13-process-to-product/) | Research before a sales call was slow, and on a full day it got skipped | How that job became a product, step by step: what an AI does, what plain code checks, and where a person decides |
| [A process worksheet](15-process-worksheet/) | Nobody can say which parts of a job to hand to an AI until the job is written down as steps | A form that asks, for each step, who does it, what checks it and when it stops, and then points at what's blank. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/15-process-worksheet/index.html). It comes with two filled-in examples |
| [Teaching a team](10-teaching-a-team/) | A client's analysts wanted AI to get things done in one shot, and their source documents came in many formats | How I taught three analysts in about nine hours, and a one-page sheet to hand to your own team |
| [A workshop kit](16-workshop-kit/) | Teaching one person at a time doesn't repeat by itself | One hour for a small group, built on that teaching: an agenda, three exercises, four made-up documents with things to catch in them, and notes for whoever leads it. I haven't run it yet |
| [The inbox assistant](09-inbox-assistant/) | Mail that needed a quick answer waited until I noticed it | A program that sorts mail and writes draft replies for you to send. It has no code that can send one. [Watch a recorded run](https://bvanorsdel.github.io/ai-operations-playbook/09-inbox-assistant/index.html) |
| [Watch, score, act](14-watch-score-act/) | Work worth answering was posted in several places, among hundreds of things that didn't fit | A system that sorts what's found, has an AI read the close ones, and waits for a person's rating before anything is drafted. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/index.html). It comes with [a guide](14-watch-score-act/guide.md) for building your own with your AI assistant, and [a starter kit](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/watch-starter.zip) to download |
| [One board for people and AI](11-shared-board/) | I couldn't see each morning what needed me and what an AI agent could get on with | A board drawn from one plain text file. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/11-shared-board/index.html) and paste in your own |
| [One reading list](12-reading-list/) | The same story arrived in several newsletters, and I missed the one that mattered | An AI merges and summarizes, and a program checks every story. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/12-reading-list/index.html) and run your own |
| [When AI should ask](01-when-ai-should-ask/) | Work kept stopping while an AI waited for my answer | Templates that say what AI may decide alone |
| [Checking yourself](07-checking-yourself/) | Nobody was checking my own set-up, or our promises to follow up | A scorecard to fill in, and a watch list |
| [Human grading](05-human-grading/) | 296 AI-written messages all passed review, and they still weren't good enough | A grading page, and the check I was missing |
| [Weekly numbers](04-weekly-numbers/) | It's hard to stop a marketing channel once you're fond of it | A one-page report with the stop rules agreed in advance |
| [Everyday work](08-everyday-work/) | AI's writing doesn't sound like you, and your mail hides what matters | A kit for your own voice, and a morning mail briefing |

**Only have two minutes?** Read [human grading](05-human-grading/).

### If you build with AI agents

| Start here | The problem | What you can use |
|---|---|---|
| [The factory line](06-factory-line/) | Several agents finish at once, and "finished" often isn't | Five skills, a small orchestrator and a merge planner |
| [Guardrails](02-guardrails/) | Written rules get forgotten, by people and by AI | Seven hooks, four checks and reports, and a register that says when to retire each hook |
| [AI reviewing AI](03-ai-reviewing-ai/) | The author of the work shouldn't be the only one checking it | A contract for reviewers, and a record of how often each one is right |
| [System map](system-map/) | A system with 85 parts doesn't fit in anyone's head | A 3D map you can fill in with your own business |

**Only want one thing?** Copy [check-the-request](06-factory-line/skills/check-the-request/SKILL.md). It's one page and needs nothing else.

## What it has done

- I graded 296 AI-written first-contact messages by hand. All of them passed, and 287 used one of a few stock phrases, or something close to one. The score had missed that.
- 1,749 software changes went through the factory between February and December 2026, from 119 in March to 476 in November.
- One cost rule was followed 27% of the time as a written note, and 99% of the time once a short script enforced it.
- Over six weeks, 319 of the main AI reviewer's 326 judged findings were recorded as real problems. Another reviewer managed 23 of 43, so its findings get a second look. The agents doing the fixing kept that record, and nobody independent has checked it.
- I had the product's briefings scored, found that fewer than half of their facts were backed by a source, and rebuilt the research. Run the same day for the same twelve prospects, the old version scored 35% and the rebuilt one 86%. It's now 96%, partly thanks to a newer AI model. AI models did the scoring. [The whole process is here](13-process-to-product/).
- A client firm told me that, a month after about nine hours of one-to-one teaching, its three analysts were typically building valuation models in half the time or less. [I didn't count that one myself](10-teaching-a-team/).

[How each of my own numbers was counted, and what it doesn't prove](notes/evidence.md). One of them surprised me: letting the AI decide more on its own did not reduce how often it asked me questions.

I haven't measured the time any of this saves. [The same page](notes/evidence.md#things-i-havent-measured) lists that and the other things I haven't measured.

## The factory in motion

[![Animation: a branching tree of files grows from December 2025 to December 24, 2026, above a timeline of pull requests merged each week, with a key to the colors on the left](media/factory-in-motion.webp)](media/factory-in-motion.webp)

This is the real project, from the first file to the morning of December 24, 2026. Every dot is a file, colored by what it's for, and every small figure is one change landing. The timeline counts merged pull requests, week by week. File names are removed. [Watch it full size](https://bvanorsdel.github.io/ai-operations-playbook/media/factory-in-motion.mp4), or read [how it was made and counted](notes/evidence.md#the-animation).

## How the factory works

A change passes through several AI agents and three points where a person decides. [The full path is here](notes/how-a-change-ships.md), with a diagram. [The tools for each step are here](06-factory-line/).

I've also written short notes on [connecting a product to AI assistants](notes/mcp-server.md) and on [what an AI should remember](notes/memory-and-instructions.md).

## What it builds

[![Animation: a guided walk through a 3D model of a made-up pet food business, one order at a time](system-map/walkthrough.webp)](https://bvanorsdel.github.io/ai-operations-playbook/system-map/index.html)

I can't show the inside of the real product, so this is a similar example to a map we made with this dark software factory. The business here is invented: made-to-order meals for dogs with allergies. The kind of map is real. It has 85 parts: 71 on six floors, and 14 outside companies floating beyond the walls. It follows one order from the first question to the follow-up text.

**[Open the map and walk through it](https://bvanorsdel.github.io/ai-operations-playbook/system-map/index.html)**, including the version where something goes wrong. [Here's how it works](system-map/).

## The tools behind it

I use a long list of products to run this, and the useful part is how close the AI gets to each one: what it can do alone, what needs my approval, and what it can never do.

- [Tools that run the factory](tools/factory.md), such as Claude Code, Linear, Codex and Better Stack
- [Tools inside the product](tools/product.md), such as Supabase, Inngest and Vercel
- [Marketing tools](tools/marketing.md), such as lemlist, PostHog and Google Search Console

## Ask your own assistant

If you'd rather not read all of this, paste one of these into ChatGPT, Claude or whichever assistant you use. It needs to be able to open web pages. Each one starts from [a single page](notes/on-one-page.md) that covers the whole repo, so the assistant doesn't have to find its way around GitHub.

### To use these ideas in your own team

```
Read https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/on-one-page.md
and open any page it links to that you need. Don't install or run anything.
If you can't open a page, say so and don't guess what it says.

Then ask me up to five questions, one at a time, about my team, the work we
repeat, the tools we already have, and what we'd never let an AI do alone.

When you have my answers, tell me:
1. The three ideas here that would help us most, and why.
2. Which one to try first, and the smallest version we could try this week.
3. What in here doesn't fit us, or isn't proven.
```

### Thinking of working with me?

Check my work before you trust it. These three ask for the gaps as well as the strengths.

To compare it with work you have in mind:

```
Read https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/on-one-page.md
and open any page it links to that you need. Don't install or run anything.
If you can't open a page, say so and don't guess what it says.

Here is the work I have in mind:
[paste a description of it, or write a few lines]

Go through what it asks for, one item at a time. For each item, say whether
this repo shows evidence of it, link the page, and say what the repo doesn't
show. Then give me five questions to ask the author that would settle the gaps.
```

For a plain-language read, if you don't work in software:

```
Read https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/on-one-page.md
and open any page it links to that you need. Don't install or run anything.
If you can't open a page, say so and don't guess what it says.

Using no technical terms, tell me:
1. What this person built, and who it was for.
2. Which parts are working tools, and which are written advice.
3. Three places where the author says what went wrong or what hasn't been
   measured, and what that tells me about how this person works.
4. What I can't tell from this repo and should ask.
```

If your worry is an AI making mistakes with customers, money or private data:

```
Read https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/on-one-page.md
and open any page it links to that you need. Don't install or run anything.
If you can't open a page, say so and don't guess what it says.

What does this person do to limit what an AI can do without asking?
Which of those limits does a tool enforce, and which depend on the AI
following instructions? What would you still want to see before trusting it?
```

## Using these

The templates are plain text. Copy them and change whatever you like.

The tools need Python 3.11 or later. The merge planner and the orchestrator also need Git, and the planner needs GitHub's `gh`. Three examples are different: the board, the reading list and watch, score, act. Their pages need only a browser, and their command-line versions need [Node](https://nodejs.org). The inbox assistant has a page too, which replays a recorded run. So does the process worksheet, and its page is the whole of it. To run every test:

```
python run_tests.py
```

Without Node, the tests of those three examples' own logic, and of the worksheet's, are skipped, and the run says how many.

The same tests run on every change, on Linux and Windows, and nothing reaches `main` until they pass: [![Tests](https://github.com/bvanorsdel/ai-operations-playbook/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/bvanorsdel/ai-operations-playbook/actions/workflows/tests.yml)

AI agents wrote the code here under my direction. All companies, messages and numbers in the samples are made up. The client in [Teaching a team](10-teaching-a-team/) is real and isn't named. The real system is private, so these are new versions of its ideas, not copies of its files.

Found a mistake? [Here's how to tell me](CONTRIBUTING.md). For a security problem, please [report it privately](SECURITY.md).

[MIT license](LICENSE).
