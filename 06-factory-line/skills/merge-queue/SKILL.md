---
name: merge-queue
description: Take a pile of open changes through approval in a safe order, one at a time. Use when several changes are waiting to be merged, or when someone asks what state the open changes are in.
---

# Work through the queue

When several agents finish at once, their changes were each tested against an older version of the project. Every one you merge makes the rest a little out of date. Someone has to pick an order, and check again at each step.

## Just want to know where things stand?

Run `python queue_plan.py` and show the table. It only reads. Stop there.

## Start with one question

Show the person the table, then ask what they approve for this run. Offer these choices:

1. **Low and medium risk without asking again. High risk comes back to me each time.** Recommended.
2. Ask me about every one.

Also ask how long the run may last. Their approval covers this run only. It ends when the time is up or the queue is empty, and it never covers a change whose risk goes up afterward.

What counts as risky comes from [`change-risk.toml`](../../change-risk.toml). Don't decide it yourself, and don't change that file during a run.

## Then repeat

1. Run `queue_plan.py` again. Never work from the last table.
2. Take the first change that's ready.
3. Bring it up to date with the main copy. **Only this one.** Updating them all means testing them all again after every merge.
4. Wait for every check to finish on the updated version.
5. Look at it once more. Is it still the version that was checked? Is the risk the same? If anything moved, go back to step 1.
6. High risk: ask the person, saying in one line what customers would notice. Otherwise, merge it under the run's approval.
7. Start the [close-out](../close-out/SKILL.md) for it. If the main copy breaks, stop the queue until it's fixed.

## Rules

- One merge at a time.
- Don't fix anything here. Send a failing change back to whoever made it.
- If a merge is refused, stop with that change and say so. Never look for a way around it.
- If you can't tell what state something is in, it isn't ready.

## Finish

List what was merged, who approved each one, what's still waiting and why.
