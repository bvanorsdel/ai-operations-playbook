# Measure before you loosen a rule

Sooner or later you'll want to let the AI do something without asking. The usual way is to decide you trust it. There's a better way: keep the rule, and record what would have happened without it.

## How it works

1. **Write the looser rule down exactly.** "Low-risk changes to help pages may go in without me."
2. **Keep approving everything yourself.** Each time, add a row that says what the looser rule would have done.
3. **Later, fill in the last column.** Did the change need a fix, or have to be undone?
4. **Set the finish before you start:** how many rows, and what result would change your mind.

| Date | Change | The looser rule says | What the person did | Needed a fix later? |
|---|---|---|---|---|
| 2027-01-05 | Reworded the refund page | Let it in | Approved | No |
| 2027-01-06 | New refund limit | Ask | Approved | No |
| 2027-01-06 | Fixed a spelling mistake | Let it in | Approved | No |
| 2027-01-08 | Shorter delivery page | Let it in | **Sent back** | - |

The rows are invented. The last one is the kind that matters: the looser rule would have let in something the person refused.

## Reading the result

- **The rule would almost never have let anything in:** it won't save you time. Ours was like that. After the first 35 changes, it would have let three through.
- **It would have let in something you sent back:** find out why before going further.
- **It agreed with you, and nothing needed fixing:** loosen it, and keep the log going for a while.

Anthropic's [Claude Approvals](https://code.claude.com/docs/en/approvals) has an observe mode that does something similar for code changes, on team plans.
