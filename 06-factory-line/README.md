# The factory line

**For:** people who build with AI agents, and have more than one running.

These are the pieces that make it a factory: how a request becomes a finished change, and what happens on both sides of the approval.

## The problem

One AI agent is easy to manage. When I started running several, four new problems showed up:

- An agent built a good fix for a problem that had been described wrong.
- Agents said they were finished when they weren't.
- Finished changes piled up, and approving one made all the others out of date.
- "Approved" was treated as "working", and nobody looked again.

## What I decided, and why

- **Check the request before the work.** It's the cheapest place to catch a mistake.
- **Let a script enforce, and let the AI judge.** The script runs each agent's tests itself. What it sees counts, and what the agent says doesn't.
- **Merge one at a time, in a planned order.** I approve a whole run once, and the risky ones still come back to me.
- **Done means someone saw it work.** The proof goes on the task.

## How it works

| Step | What to use | What it gives you |
|---|---|---|
| 1. Check the request | [Skill](skills/check-the-request/SKILL.md) | Each claim marked confirmed, wrong or unknown, before anything is built |
| 2. Split a big job | [Skill](skills/run-parallel-agents/SKILL.md) and [`orchestrate.py`](orchestrate.py) | Agents on separate copies, none of them owning the same file, each one checked again by the script |
| 3. Describe the change | [Template](description-template.md) and [`check_description.py`](check_description.py) | No change without a reason, a test, a risk and a word on whether it was reviewed |
| 4. Work through review | [Skill](skills/review-loop/SKILL.md) | A record a person can read, and rules for when to stop |
| 5. Merge in order | [Skill](skills/merge-queue/SKILL.md), [`queue_plan.py`](queue_plan.py) and [one risk list](change-risk.toml) | A table of what's waiting, what's risky and what goes next |
| 6. Close it out | [Skill](skills/close-out/SKILL.md) | Proof that it works, and a route for every loose end |

```
$ python queue_plan.py --file sample/queue.json

Order Change  State             Risk    Who says yes        Title
1     #43     ready             medium  the run's approval  Help page: how long a refund takes
2     #41     ready             high    a person, each time Refuse a second refund
3     #42     ready             medium  the run's approval  Refund email
-     #44     checks running    low     the run's approval  Faster order search

#41 is high risk: Money
```

### Try it

- **Start with one skill.** Copy `check-the-request` into `.claude/skills/` in your project. It needs nothing else.
- **For the queue,** put your own folders in `change-risk.toml`. Anything you don't list counts as high risk, so it comes back to a person. Then run `queue_plan.py` in a project on GitHub. It uses GitHub's [`gh`](https://cli.github.com) tool, and it only reads.
- **For parallel agents,** copy [the sample plan](sample/plan.toml), change it to fit, and run `python orchestrate.py check plan.toml`. That step starts nothing. The `run` step starts real agents, and they cost real money.

The skills link to other pages in this repo. If you copy one, change those links or bring the pages along.

## Does Claude Code already do this?

Some of it. I compared these against [its documentation](https://code.claude.com/docs) on December 24, 2026. I didn't test them side by side, and this will change.

| Piece | What's built in | What these add |
|---|---|---|
| Check the request | Nothing I found | The whole step |
| Parallel agents | [Workflows](https://code.claude.com/docs/en/workflows) and [agent teams](https://code.claude.com/docs/en/agent-teams) | Refusing a plan with shared files, and re-running every agent's checks |
| Review loop | [Watching a change and fixing what comes up](https://code.claude.com/docs/en/ship-command). **Start there** | The record and the brakes |
| Merge queue | Merging one change when it's ready | An order for many, and one approval for a whole run |
| Close-out | Tidying up old copies | The proof, and a route for loose ends |

## What it changed

- Between October 31 and December 24, 2026, our own versions ran 507 times for review, 502 for close-out and 321 for checking a request and building it.
- On November 13, one queue run merged and closed out 21 changes in about eight hours.

Those numbers show use. They don't show how much time was saved, because [I didn't measure it](../notes/evidence.md).

## What these can't do

- **The separate copies aren't a sandbox.** Agents and their tests run with your access to your computer. The checks catch mistakes and careless work. They won't stop an agent that sets out to cheat.
- **Your own Git hooks don't run on these branches.** The orchestrator switches them off, because an agent could have changed one. If you rely on a hook, such as a scan for passwords, run it on the combined branch.
- **An agent can weaken its own tests.** The orchestrator runs whatever tests are there. That's why a reviewer still reads the change.
- **The queue only plans.** Lock your main copy in GitHub, so that nothing gets in without its checks, whoever asks.

The orchestrator we run is about 7,000 lines, mostly for surviving our own tools. This one is about 290 and was written for this repo. It has been tested here, but it hasn't built a product.

## What I'd do differently

I'd write the close-out first. It was the step I did by hand the longest, typing the same paragraph after every change.
