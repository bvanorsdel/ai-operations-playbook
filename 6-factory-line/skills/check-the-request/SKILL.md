---
name: check-the-request
description: Check that a task's claims are true before doing it, then carry it to a finished change that someone can review. Use when starting any task, ticket or bug report that someone wrote from memory.
---

# Check the request, then do it

People write requests from memory, and memory is sometimes wrong. A good fix for a problem that doesn't exist is still wasted work, and it can break something.

## 1. Read the whole request

Read the description, the comments and any pictures. If you can't open them, stop and say so. Never work from the title alone.

## 2. Make sure it isn't already done

Look for a finished or open change for the same task. If you find one, stop and report it. A note that says "still to do" is not proof.

## 3. Test every claim

List each statement of fact in the request, such as "the button does nothing on phones" or "the report runs at 6". Mark each one:

| Mark | Meaning |
|---|---|
| Confirmed | You saw it yourself, and can say where |
| Wrong | You looked, and it's different |
| Unknown | You can't check it from here |

Look things up in the real files and the practice system. Looking is free. Don't change anything yet.

**If a claim is wrong and it changes what should be built, stop and tell the person.** Say what you found, and what you'd do instead.

## 4. Sort what's left

- **Do it:** the goal is clear, and a test can prove it works.
- **Ask:** only a person can decide. It changes what a customer sees, costs money, or can't easily be undone. First ask yourself whether a quick measurement would settle it. If so, measure.
- **Blocked:** something else has to happen first. Name it.

A purely technical question is yours to answer. Decide, and log it in one line.

## 5. Write one page before starting

The goal in one sentence, the claims you confirmed or corrected, how anyone will know it worked, and what you won't touch.

## 6. Do the work

- Work on a separate copy.
- Write a test that fails for the right reason, then make it pass.
- Run every check yourself.
- Have a reviewer that didn't write the change look for what's wrong with it. A different company's AI is best.
- Describe the change under four headings: what changed, why, how to test it, and what could go wrong. Say whether it was reviewed, and what the review found.

Then stop. Someone else decides whether it goes in.
