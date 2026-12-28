---
name: review-loop
description: Work through reviewer comments and failed checks on an open change until it's clean, with a written record of every decision and rules for when to stop. Use when reviewers or automatic checks have responded to a change.
---

# The review loop

Claude Code can already watch a change and answer comments. Start with that. This adds two things it leaves to you: **a record a person can read**, and **brakes**, because a loop that fixes its own fixes can run forever.

## Each round

1. **Read the checks first, then the comments.** Read all of them before changing anything.
2. **Sort every finding** into one of [six results](../../../03-ai-reviewing-ai/finding-dispositions.md). Look at the file yourself before you call a finding real or false.
3. **Fix the real ones together.** If a finding is one case of a pattern, look for the other cases now.
4. **Prove each fix.** Undo it, see a test fail, then put it back.
5. **Have someone else check the fixes.** For a security fix, ask them to break it, not to review it.
6. **Send everything once.** Each time you send a change, every reviewer starts again.
7. **Write the round in the record.**

A check that hasn't reported isn't a pass. Neither is a reviewer that said nothing. Write "no answer yet".

## The record

Keep one file per change. A new session, or a person, should be able to pick up from it cold.

| Round | Finding | Who found it | Result | What was done, in plain words |
|---|---|---|---|---|
| 1 | Refund could be sent twice | vendor-a | fixed | The second click now does nothing |

Below the table, keep three lists:

- **Decided without asking:** the question, the choice, the reason, and how to undo it.
- **Turned down:** findings that were wrong, and how you know. This stops the same argument next round.
- **Waiting for a person.**

Read the first list back to the person before they approve the change.

## Brakes

| Sign | What to do |
|---|---|
| Half or more of this round's findings come from your last fix | Stop fixing. You're making it worse. Look at the approach |
| It's round three and there are still new findings | Ask whether the approach is wrong before fixing one more |
| A fix makes a file a quarter longer | A smaller fix probably exists. Look for it |
| The same check fails twice with no change to the code | Treat it as real. One retry is enough |
| A security fix gets broken twice | Stop and tell the person. The idea is wrong, not the detail |

## When to ask

Follow your [decision rights](../../../01-when-ai-should-ask/decision-rights-template.md). Always ask before accepting a real problem, putting off a serious one, spending money, touching a live system or approving the change itself.

## Finished means

Every check has reported and passed, every finding has a result, and the latest version is the one that was reviewed. Then say so, and stop. A person approves it.
