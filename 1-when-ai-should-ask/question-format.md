# How an AI should ask a question

A good question can be answered once, by a tired person on a phone who has not seen the conversation. If it takes a second message to understand, it failed.

## The format

1. **Which piece of work this is.** Name it by what it does, never by a ticket number alone.
2. **Why it matters.** Say who would notice and what happens if it waits.
3. **The options.** Give each one its cost and how to undo it.
4. **One recommendation, with a reason.** If the AI is unsure, it still gives its best lean, marks it "low confidence", and says what would change its mind.
5. **What was checked and what was assumed.**

Name who does each step. "Dana sends the letter" is clear a week later. "You send it" is not.

## Before

> The vendor file has 14 mismatches against the PO export. Should I use fuzzy matching at 0.85 or flag for manual review?

The reader has to work out what this is for, what 0.85 means, and what goes wrong either way.

## After

> **Supplier payments for Friday's run.** Fourteen of 212 invoices have a supplier name that does not exactly match our purchase orders, usually because of "Inc." or a typo. Until they are settled, those 14 suppliers will not be paid on Friday.
>
> **Option 1 (recommended): Dana checks the 14 by hand.** About 20 minutes, and it lowers the risk of paying the wrong supplier.
>
> **Option 2: the assistant matches close names on its own.** No work for Dana, but a wrong match pays the wrong supplier, and getting money back is slow.
>
> **Why option 1:** 20 minutes is cheap next to one misdirected payment.
>
> **Checked:** all 14 amounts match their purchase orders. **Assumed:** Dana is in on Thursday.
