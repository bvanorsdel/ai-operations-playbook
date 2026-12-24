---
name: run-parallel-agents
description: Plan and run several AI agents on one job at the same time, using orchestrate.py. Use when a job has three or more parts that touch different files, or when someone asks for work to be split between agents.
---

# Run agents in parallel

You lead. The script enforces. It makes the separate copies, starts the agents and checks their work, so a mistake in your judgment costs a retry and never a bad result.

## Is it worth it?

Use this only when there are three or more parts that are ready now and touch no files in common. For one or two parts, or parts that all touch the same file, use one agent and do them in order. Coordinating isn't free.

## Plan

1. List the parts, and the exact files or folders each one changes. Include its tests.
2. If two parts need the same file, give both to one lane, or move that file to a step before or after.
3. Write each task so that someone who has never seen this conversation could do it: the goal, the facts, how to know it worked, what to leave alone.
4. Put it in a plan file. [This is an example](../../sample/plan.toml).
5. Run `python orchestrate.py check plan.toml`. Fix the plan until it passes. Never edit the script to make a plan pass.
6. **Show the person the plan and wait for a yes.** Say how many agents will run, and what that costs if you know.

## Run

1. `run` starts every agent. Wait for it. Don't check in on them.
2. `verify` runs the checks again for each lane. **Never tell anyone a lane is done because the agent said so.** Quote what `verify` said.
3. If a lane fails, read its log and find out why.
   - The task was unclear: fix the plan, then run that part again as a new wave.
   - It needed a file it didn't own: the split was wrong. Tell the person, and suggest a better one.
   - It failed the same way twice: stop. The plan is the problem.
4. `combine` puts the passing work on one new branch and checks it as a whole. Parts that pass alone can still fail together.

## Finish

Have the combined branch reviewed as one change. Then report which lanes passed, which failed and why, and what you decided without asking. Don't merge it.

If an agent asks a question that belongs to the person, pass it on word for word. Don't answer it yourself.
