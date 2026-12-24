# AI operations playbook

I design the systems that make AI agents reliable enough for real work.

I'm a product manager and builder. I founded a B2B software product, and I develop it with what people call a dark software factory: AI agents write, test and review the code, and a person stays at the controls. I decide what gets built and what reaches customers.

This repo holds five pieces of that system, rewritten so other teams can use them. Each one starts with a business problem and ends with what I would do differently.

## The factory in motion

[![Animation: a branching tree of files grows from December 2025 to December 24, 2026, above a timeline of pull requests merged each week](media/factory-in-motion.webp)](media/factory-in-motion.webp)

This is the real project, from the first file to the morning of December 24, 2026. Every dot is a file, and every small figure is one change landing. The timeline counts merged pull requests, week by week. File names are removed. [Download the full-size video](media/factory-in-motion.mp4?raw=true), or read [how it was made and counted](notes/evidence.md#the-animation).

## The five examples

| | The problem | What's inside |
|---|---|---|
| [1. When AI should ask](1-when-ai-should-ask/) | Work kept stopping while an AI waited for my answer | Templates for any team, no code needed |
| [2. Guardrails](2-guardrails/) | Written rules get forgotten, by people and by AI | Three automatic checks, and a register that says when to retire each one |
| [3. AI reviewing AI](3-ai-reviewing-ai/) | The author of the work shouldn't be the only one checking it | A contract for reviewers, and a record of how often each one is right |
| [4. Weekly numbers](4-weekly-numbers/) | It's hard to stop a marketing channel once you're fond of it | A one-page report with the stop rules agreed in advance |
| [5. Human grading](5-human-grading/) | 296 AI-written messages all passed review, and they still weren't good enough | A grading page, a guide, and the check I was missing |

If you only have two minutes, read [example 5](5-human-grading/). If you lead a team that is new to AI, start with [example 1](1-when-ai-should-ask/).

## What it has done

- 1,749 software changes went through the factory between February and December 2026, from 119 in March to 476 in November.
- One cost rule was followed 27% of the time as a written note, and 99% of the time once a short script enforced it.
- Over six weeks, 319 of the main AI reviewer's 326 judged findings were recorded as real problems. Another reviewer managed 23 of 43, so its findings get a second look. The agents doing the fixing kept that record, and nobody independent has checked it.

[How each number was counted, and what it doesn't prove](notes/evidence.md). One of them surprised me: letting the AI decide more on its own did not reduce how often it asked me questions.

## How the factory works

A change passes through several AI agents and three points where a person decides. [The full path is here](notes/how-a-change-ships.md), with a diagram.

I've also written short notes on [connecting a product to AI assistants](notes/mcp-server.md) and on [what an AI should remember](notes/memory-and-instructions.md).

## What it builds

[![Animation: a guided walk through a 3D model of a made-up pet food business, one order at a time](system-map/walkthrough.webp)](system-map/)

I can't show the inside of the real product, so this is a similar example to a map we made for one of our other projects with this dark software factory. The business here is invented: made-to-order meals for dogs with allergies. The kind of map is real. It has 85 parts on six floors, with the outside companies floating beyond the walls, and it follows one order from the first question to the follow-up text.

[Open the map and walk through it yourself](system-map/), including the version where something goes wrong.

## The tools behind it

I use a long list of products to run this, and the useful part is how close the AI gets to each one: what it can do alone, what needs my approval, and what it can never do.

- [Tools that run the factory](tools/factory.md), such as Claude Code, Linear, Codex and Better Stack
- [Tools inside the product](tools/product.md), such as Supabase, Inngest and Vercel
- [Marketing tools](tools/marketing.md), such as lemlist, PostHog and Google Search Console

## Ask your own assistant

If you'd rather not read all of this, paste the following into ChatGPT, Claude or whichever assistant you use. It needs to be able to open web pages.

```
Read https://github.com/bvanorsdel/ai-operations-playbook, including the pages
in the numbered folders and the tools folder. Don't install or run anything.

Then ask me up to five questions, one at a time, about my team, the work we
repeat, the tools we already have, and what we'd never let an AI do alone.

When you have my answers, tell me:
1. The three ideas here that would help us most, and why.
2. Which one to try first, and the smallest version we could try this week.
3. What in here doesn't fit us, or isn't proven.
```

## Using these

The templates are plain text. Copy them and change whatever you like.

The tools need Python 3.11 or later and nothing else. To run every test:

```
python run_tests.py
```

AI agents wrote the code here under my direction. All companies, messages and numbers in the samples are made up. The real system is private, so these are new versions of its ideas, not copies of its files.

[MIT license](LICENSE).
