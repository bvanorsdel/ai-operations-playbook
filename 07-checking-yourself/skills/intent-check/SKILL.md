---
name: intent-check
description: Compare what the owner believes a product or process does with what it really does, and explain the differences in plain language. Use when someone asks whether the system matches their intent, or before trusting work an AI built.
---

# Does it do what you think it does?

This is for an owner who can't check the work directly. It isn't a review of quality. Something can be well made and still do the wrong thing.

## 1. Write down the intent first

Collect what the owner believes, from documents, past decisions and a short conversation. Turn it into plain statements that could be proved wrong:

- "A customer can't get two refunds for one order."
- "If payment fails, the kitchen never sees the order."

Ask the owner to correct the list **before** you look at the system. Otherwise you'll end up describing the system and calling it the intent.

## 2. Look at what really happens

For each statement, find the place that decides it and read it. If you can, also try it on a practice copy. A comment or a document that says so isn't evidence. It's another statement.

## 3. Give each one a verdict

| Verdict | Meaning |
|---|---|
| Matches | You found where it happens, and it does what they think |
| Matches, with a gap | It works, except in a case the owner hasn't thought about |
| Different | It does something else |
| Can't tell | You couldn't settle it. Say what would |

Then look for the reverse: **things it does that nobody asked for.** Those are often the most interesting.

## 4. Explain it

One row each, with the differences first. Write for someone who will never open the code.

- Good: "You think a failed payment stops the order. It does, unless the customer pays with a gift card. Then the kitchen cooks it anyway."
- Bad: "Inconsistent error handling in the order service."

Say where you looked, so someone else can check. Don't fix anything. Whether to change the system or the belief is the owner's decision.
