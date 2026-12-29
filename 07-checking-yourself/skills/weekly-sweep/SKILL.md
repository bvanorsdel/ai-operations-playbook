---
name: weekly-sweep
description: Go through the watch list once a week. Run every check that's due, close what's settled, and turn what went wrong into real work. Use on a weekly schedule, or when someone asks what is being watched.
---

# The weekly sweep

1. **Collect.** Search this week's reports and review records for "we'll watch", "keep an eye on" and "see if it happens again". Each one becomes an entry on the [watch list](../../watch-list.md), or gets dropped with a reason.
2. **List.** Run `python check_watches.py --due`. Fix any entry it can't read.
3. **Check.** Do each check that's due, exactly as written, up to twenty. The oldest go first. Only look. Don't change anything, spend anything or contact anyone. If a check needs a person, list it for them with the one thing they have to do.
4. **Decide,** for each one:
   - It settled: move it to Closed, with the result you saw.
   - It went wrong: create a task, link it, and close the watch.
   - It's too early to tell: write down what you saw, and set the next date.
   - You couldn't check: say why. **Never close a watch you couldn't check.**
5. **Prune.** If a watch has been put off three times, ask whether anyone still cares. Drop it if not.
6. **Report** in five lines or fewer: how many were checked, closed, turned into work and dropped, and what needs a person.
