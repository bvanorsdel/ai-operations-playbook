---
name: close-out
description: Finish a change after it's been merged. Prove it works, record the proof, and give every loose end somewhere to go. Use right after a change is merged, or when someone asks whether something is really done.
---

# Close it out

Merged means the change was accepted. It doesn't mean it works. This is the part people skip.

It's safe to run this twice. Before each step, check whether it's already been done.

## 1. Confirm what went in

Check that it was merged, and note the exact version. Reread its description: what did it promise, how did it say to test it, and what did it say to watch?

## 2. Watch the main copy

Wait for the checks on the main copy to finish. Then confirm that the running system is on the new version. Read the version from the system itself. "The deploy finished" isn't the same thing.

If something broke, that comes first. Tell the person now, with the way to undo it.

## 3. Prove it works

For each promise, get evidence you saw yourself: the page, the record, the number, the message that arrived. Use the practice system where you can.

| Task | Proof | Seen where | Verdict |
|---|---|---|---|
| Second refund is refused | Tried it twice. The second said "already refunded" | Practice site | Done |
| Refund email arrives | Not tested. Needs a real inbox | - | Not done yet. Dana to check |

**Only a task with proof is done.** For the rest, name what's missing and who can supply it. A passing test isn't proof that the live system works.

Reading a live system is fine. Changing it, spending money or messaging a real person needs a yes first.

## 4. Give every loose end a route

Go through the review record and your own notes. Everything unfinished gets exactly one of these:

- **Do it now:** it's small, and it belongs to this change.
- **A new task:** written so a stranger could do it.
- **Watch it:** on the [watch list](../../../07-checking-yourself/watch-list.md), with a check and a date.
- **Drop it:** with a reason.

"We'll keep an eye on it" isn't on the list.

## 5. Tidy up

Remove the separate copies and branches that belong to this change. Look inside each one first. If it holds work that isn't saved anywhere else, leave it and say so.

## 6. Report

Use the [five-line report](../../../01-when-ai-should-ask/end-of-work-report.md). Lead with whether customers will notice anything.
