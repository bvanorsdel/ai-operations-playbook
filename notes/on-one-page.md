# The whole repo on one page

This page is for people short on time, and for AI assistants asked to read the repo for someone. Every link is a full web address, so it can be followed from anywhere.

## Who wrote it

I'm Bill Van Orsdel, a product manager and builder. For 20 years I changed how sales, marketing and operations teams work, mostly through CRM programs, and trained the people who had to use the result. Since 2022 I've done the same with AI. I trained client teams to use it, and then founded SalesBriefAI (https://salesbriefai.com), a B2B software product that does a salesperson's research before a call.

AI agents write, test and review that product's code. I decide what gets built and what reaches customers. I don't read code line by line, so I built ways to trust the work without doing so. More about me: https://www.linkedin.com/in/billvanorsdel

## What's here

Fourteen examples and a map. Thirteen come from my own business and one from teaching a client's team. Each example is a short page that gives the problem, the decision, how it works, what changed, and what I'd do differently.

For people who lead a team. None of these needs any code to read.

| Example | The problem | What's in it |
|---|---|---|
| [One process, start to finish](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/13-process-to-product/README.md) | Research before a sales call was slow, and on a full day it got skipped | How that job became the product, SalesBriefAI, step by step. An AI researches and writes with two abilities only, searching and reading. Plain code checks each fact against the page it came from, a second AI reads the result against its sources, and a person decides the ones the checks hold back. The product writes a first-contact message and never sends one |
| [Teaching a team](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/10-teaching-a-team/README.md) | A client's analysts wanted AI to get things done in one shot, and their source documents came in many formats | How I taught three analysts at a business valuation firm, one at a time, in about nine hours over three weeks. Most of the time went into cleaning up what clients sent in before any model was built. Includes [a one-page sheet](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/10-teaching-a-team/leave-behind.md) to hand to a team. The firm said its analysts' productivity doubled a month later |
| [The inbox assistant](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/09-inbox-assistant/README.md) | Support questions and sales replies waited until I noticed them | A program that drops machine mail for free, has an AI sort the rest and write replies, and saves them as drafts for a person to send. A billing question, or a message that uses a listed word such as lawyer or refund, is marked for a person to decide. The program has no code that can send mail or reach the network, and a test fails if an ordinary change adds some |
| [Watch, score, act](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/14-watch-score-act/README.md) | Work worth answering was posted in several places, among hundreds of things that didn't fit | A system for anything posted in public and worth answering quickly, shown on tenders. Rules drop repeats and poor fits and keep the reason. An AI reads the rest and gives each a verdict, and the verdict is checked. A person then rates each one, and only a 4 or a 5 goes on to a draft. Nothing is ever sent. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/index.html) in a browser. It comes with [a guide](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/14-watch-score-act/guide.md) that a person and their AI assistant can follow, step by step, to build their own, and [a starter kit](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/watch-starter.zip) to download: one folder with the guide, the working files, every prompt, and a sheet of standing instructions the assistant reads at the start of every chat |
| [One board for people and AI](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/11-shared-board/README.md) | I couldn't see each morning what needed me and what an AI agent could get on with | A board drawn from one plain text file that a person and an AI agent both edit. Each card says who must act: a person, an agent, or an agent with a person approving. It flags cards that break the file's rules or disagree with the issue tracker, reports any line it doesn't understand, and never ticks a card itself. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/11-shared-board/index.html) in a browser and paste in your own file. The page only reads, and it has no code that sends what you paste |
| [One reading list](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/12-reading-list/README.md) | The same story arrived in several newsletters, and I missed the one that mattered | An AI merges the repeats and writes a short summary of each story. Web addresses are swapped for numbers before it reads, so it can only point at a link that exists. A program then checks every story and throws away any that fails, with the reason. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/12-reading-list/index.html) in a browser and run your own newsletters through it with the assistant you already use |
| [When AI should ask](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/01-when-ai-should-ask/README.md) | Work stopped while an AI waited for answers it didn't need | Templates that split decisions into "AI decides", "AI asks" and "never", filled in for expense review and new-hire setup |
| [Human grading](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/05-human-grading/README.md) | 296 AI-written first-contact messages all passed review and still weren't good enough | A grading page that runs on your own computer, and a check for messages that all sound the same |
| [Weekly numbers](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/04-weekly-numbers/README.md) | Marketing results sat in three tools, and it was easy to give a favorite channel one more week | A one-page weekly report. An AI gathers the counts, a fixed script applies stop rules agreed in advance, and a person decides |
| [Checking yourself](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/07-checking-yourself/README.md) | Nobody was checking the set-up itself, or promises to follow up | A scorecard, a list of promises with dates, and a log to fill in before any rule is loosened |
| [Everyday work](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/08-everyday-work/README.md) | AI's writing didn't sound like me, and my mail hid what mattered | A kit for teaching an AI your own voice, and a morning mail briefing that reads and sorts, and is told never to act |

For people who build with AI agents.

| Example | The problem | What's in it |
|---|---|---|
| [The factory line](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/06-factory-line/README.md) | Several agents finish at once, and "finished" often isn't | Five skills, a small program that runs agents side by side and re-runs their tests itself, and a planner for the order in which changes go in |
| [Guardrails](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/02-guardrails/README.md) | Written rules get forgotten, by people and by AI | Seven small scripts. Three can stop an action before it happens. The others send work back, keep a log or show open work. A register says why each exists and when to retire it |
| [AI reviewing AI](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/03-ai-reviewing-ai/README.md) | The author of the work shouldn't be the only one checking it | A contract for reviewers from different AI companies, and a record of how often each one is right |
| [System map](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/system-map/README.md) | A system with 85 parts doesn't fit in anyone's head | A 3D map of a made-up business that follows one order from the first question to the follow-up text. [Open it](https://bvanorsdel.github.io/ai-operations-playbook/system-map/index.html) in a browser. An assistant will see only its text |

Other pages:

- [How a change ships](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/how-a-change-ships.md): the path a change takes through several AI agents, and the three points where a person decides
- [The tools, and how close the AI gets to each one](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/tools/README.md): every action goes on one of three lists, which are go ahead, ask first and never. Separate pages cover the tools that [run the factory](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/tools/factory.md), the tools [inside the product](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/tools/product.md) and the [marketing tools](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/tools/marketing.md)
- [Connecting a product to AI assistants](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/mcp-server.md)
- [What an AI should remember](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/memory-and-instructions.md)

## What has been measured

- 1,749 software changes went through this way of working between February and December 2026, from 119 in March to 476 in November.
- One cost rule was followed 27% of the time as a written note, and 99% of the time once a short script enforced it.
- Over six weeks, 319 of the main AI reviewer's 326 judged findings were recorded as real problems. Another reviewer managed 23 of 43, so its findings get a second look.
- In September I found I had accepted the AI's recommendation 91% of the time in review sessions, so decisions that are cheap to undo stopped waiting for me. A wider recount gave 775 of 871 (89%). The change did not reduce how often the AI asks me questions.
- The product's briefings were scored, and fewer than half of their facts were backed by a source, so the research was rebuilt. Run the same day for the same twelve prospects, the old version scored 35% and the rebuilt one 86%. It's now 96%, partly thanks to a newer AI model. AI models did the scoring, on test orders. [The whole process](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/13-process-to-product/README.md).
- 296 AI-written first-contact messages were graded by hand. All passed, and 287 used one of a few stock phrases, or something close to one. The score had missed that.

[How each number was counted, and what it doesn't prove](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/notes/evidence.md).

## What this repo doesn't show

Read these before drawing a conclusion.

- **Time or money saved.** I haven't measured time saved per change or per week, or cost per change. I also haven't measured whether fewer problems reached customers.
- **Anyone else's results.** All but one of these examples was built for one business, my own, and tested on my own work. The first examples were published on December 23 and 24, 2026, so there are no outside users to point to yet. The exception is [Teaching a team](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/10-teaching-a-team/README.md). Its result is what the client told me, written down about a year later.
- **Independent checking.** The real system is private. The numbers are my own counts, and the review records were kept by the AI agents doing the fixing.
- **The real code.** These are new versions of the ideas, written for this repo. AI agents wrote the code under my direction. All companies, messages and numbers in the samples are made up.
- **My earlier work.** The CRM programs and most of the client training are described on LinkedIn. One piece of client training is written up here. Nothing else documents them.

## What you can try

- **With nothing installed:** watch [the inbox assistant](https://bvanorsdel.github.io/ai-operations-playbook/09-inbox-assistant/index.html) handle nine messages in a recorded run, rate a shortlist of tenders on [the watch, score, act page](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/index.html) or paste in notices of your own, open [the board](https://bvanorsdel.github.io/ai-operations-playbook/11-shared-board/index.html) and paste in your own task file, run your own newsletters through [the reading list](https://bvanorsdel.github.io/ai-operations-playbook/12-reading-list/index.html), open the [3D map](https://bvanorsdel.github.io/ai-operations-playbook/system-map/index.html), hand [the one-page sheet](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/10-teaching-a-team/leave-behind.md) to an analyst, or copy any template from [When AI should ask](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/01-when-ai-should-ask/README.md) or [Checking yourself](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/07-checking-yourself/README.md). They're plain text.
- **With Claude:** copy a skill folder into `.claude/skills/` in your project. [Check the request](https://github.com/bvanorsdel/ai-operations-playbook/blob/main/06-factory-line/skills/check-the-request/SKILL.md) is one page and needs nothing else.
- **With Python 3.11 or later:** the inbox assistant runs on nine sample messages with recorded answers, so no AI is asked and nothing is spent. The grading page and the weekly report also run on your own computer. The guardrail hooks also need Claude Code. The program that runs agents side by side and the planner need Git, the planner needs GitHub's `gh` tool, and starting real agents costs real money. The command-line versions of the board, the reading list and watch, score, act need Node. Every test runs with `python run_tests.py`, and they all run again on GitHub after every change.
