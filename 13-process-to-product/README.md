# One business process, start to finish

**For:** anyone wondering whether work they do by hand could become an AI tool. No code to read.

Most of the other examples in this repo are pieces. This is the product they were built for: [SalesBriefAI](https://salesbriefai.com), which began as a job I did by hand.

## The problem

Before a first call or email to a new lead, a salesperson does research. I did it like this:

1. Read the company's website.
2. Look up the person I was about to contact.
3. Look for a reason to talk now: news, a new hire, a change of direction.
4. Put all of that next to what I sell, and work out why this person should care.
5. Write an opening line, a few talking points and one question worth asking.

None of it is hard. It's slow, it's easy to get lost in, and on a full day it gets skipped. It could swallow an hour for one lead.

## What I decided, and why

I wrote the job down as steps first, and for each step asked who should do it: plain code, an AI, or a person.

- **The salesperson says what they sell, once.** Research with no point of view is a pile of facts. The briefing is built around what this salesperson offers.
- **An AI does the research and the writing, with two abilities only.** It can search the web and read pages. It can't send anything, contact the prospect, or write to anyone's sales system.
- **Plain code checks what the AI wrote.** Every fact comes with the passage it was taken from. Code looks for that passage in the pages the AI actually read. A fact it can't find is labeled as unconfirmed.
- **A second AI reads the briefing against its sources** and cuts or softens what they don't support.
- **A person decides the doubtful ones.** If a check finds a fault in the writing, or can't be sure the research is about the right company, the briefing is held for me.
- **The salesperson sends the message.** The product writes a first-contact message. It never sends one.
- **Money follows the result.** Credits are held when an order is placed and charged only when a briefing is delivered. A bad one can be handed back.

## How it works

| Step | Done by | What stops a mistake |
|---|---|---|
| 1. Say what you sell, pick a sales approach, add samples of your own writing | The customer | A description too thin to use is refused before anything is spent |
| 2. Check the order | Code | A prospect on the do-not-research list is refused |
| 3. Hold the credits | Code | Nothing is charged yet |
| 4. Research the prospect and write the briefing | An AI, in one call | It can only search and read. A time limit ends a run that wanders |
| 5. Check each fact against the page it came from | Code | A fact whose passage isn't in a page the AI read is labeled unconfirmed |
| 6. Read the briefing against its sources | A second AI | Statements with no support are cut or softened |
| 7. Decide whether it can go out | Code, then a person | A fault in the writing, or doubt about the company, holds it for me. Thin research goes out with a notice that says so |
| 8. Check the first-contact message | Code, with one AI rewrite | 40 words at most, one question, and none of the stock closing lines. One that fails gets one rewrite at most. If it still fails, it's removed |
| 9. Deliver, then charge | Code | Only a delivered briefing is charged. An order that gets stuck before the work starts is closed, and its credits are released |
| 10. Rate it | The customer | The lowest rating, with a comment, returns the credits, within limits |

A briefing shows its sources beside its facts. What the research couldn't confirm isn't hidden. It's labeled, and open questions can go on a short list to ask on the call.

The rule in step 8 about stock closing lines came from [reading 296 messages by hand](../05-human-grading/).

## What it changed

In early December 2026 I had six of the product's briefings scored, fact by fact. Fewer than half of the facts were backed by a source the briefing gave.

That wasn't good enough, so I rebuilt the research. The old version worked in separate steps: some searched, some gathered, and a separate AI wrote from what they found. The new one is steps 4 and 5 above: one call that researches and writes, then a check in plain code. The second read in step 6 was already there, and it stayed.

On December 16 I ran both versions on the same day, for the same twelve prospects:

| | Old version | Rebuilt |
|---|---|---|
| Facts backed by a source the briefing gave | 35% | 86% |
| Facts confirmed true | 76% | 93% |
| Usefulness, out of 5 | 2.85 | 4.13 |

Most of the facts that weren't confirmed true couldn't be settled either way. Few were found to be wrong.

Six days later, after a round of fixes and a move to a newer AI model, the same twelve prospects scored 96% backed and 410 of 411 confirmed true. Part of that last gain came from the model: the same rebuild on the older model scored 90% and 97% that day.

In that last round, half of the orders were delivered within about six minutes, and the slowest took about 13.

[How these were counted](../notes/evidence.md).

I haven't measured the time it saves a salesperson. The goal is to turn that hour of research into five minutes of reading.

## What I'd do differently

I'd start with the simple shape. The first version had a step for everything. One call followed by a plain check beat it, and it's easier to reason about. I'd add a step only when a measurement asked for one.

## What this doesn't show

- **Scale.** It's a young product with few customers so far. The scores above come from test orders for twelve prospects, not from customers' orders. One of the twelve was me.
- **Human judging.** The fact checks and the usefulness scores were done by AI models, and the judges weren't told what they were reading. Judges are swayed by whatever else they read that day, so usefulness scores from different days can't be set side by side.
- **A perfect record.** 96% is not all of them.
- **The second read as a guarantee.** If that step fails to run, the briefing still goes out, with the labels from the code check.
- **Every order on the new version.** If the new research fails twice on an order, that order falls back to the old version.
- **The hour.** That's my own estimate of the job by hand. I never timed it.
- **The code.** The product's code is private. The other examples here are new versions of its ideas, not copies.

## Where the rest of this repo fits

| Part of the product | Example |
|---|---|
| How its code gets written and checked | [The factory line](../06-factory-line/), [Guardrails](../02-guardrails/), [AI reviewing AI](../03-ai-reviewing-ai/) |
| How I found the stock phrases in its messages | [Human grading](../05-human-grading/) |
| How its support mail gets a first answer | [The inbox assistant](../09-inbox-assistant/) |
| How its marketing channels are judged | [Weekly numbers](../04-weekly-numbers/) |
| What a system like it looks like in one picture | [The map](../system-map/) |
