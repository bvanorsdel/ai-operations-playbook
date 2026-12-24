# Everyday work

**For:** anyone. Neither of these has anything to do with software.

## The problem

Two parts of my day kept giving AI's help away. Things it wrote for me didn't sound like me. And the messages that mattered were buried among the ones that didn't, across several mailboxes.

## What I decided, and why

- **Writing:** teach the AI how I sound from things I wrote myself, and approve every sample one at a time. Then use a second tool to take out what still sounds like a machine.
- **Mail:** let the AI read and sort, and never act. An email can contain instructions written by a stranger. An AI that reads your mail and can also send it is a risk I don't need.

## How it works

### Sound like yourself: use both tools

| | [Your voice](voice/SKILL.md) | [Humanizer](https://github.com/blader/humanizer) |
|---|---|---|
| What it does | Adds what makes writing yours | Removes what makes writing sound like AI |
| Made by | You, from your own writing | Someone else. It's free, under the MIT license |
| Used alone | Still picks up AI habits | Clean, but it could be anybody |

I use both, and I think you should too. **Voice goes first and the humanizer second. Where they disagree about wording, your voice wins.** Then check that no facts changed, because either one can add a detail that sounds right and isn't true.

To start, copy the `voice` folder into `.claude/skills/my-voice`, find five to ten things you wrote without AI, and ask Claude to build the profile. Keep the finished samples private. They'd let anyone imitate you.

### Know what's waiting: the mail briefing

[The skill](mail-briefing/SKILL.md) reads your new mail once a day and tells you what needs you, what's still open and what it couldn't read. Fill in the four lines at the end first. Then run it by hand for a week before you put it on a schedule.

## What it changed

The voice skill ran 49 times between October 31 and December 24, 2026. I haven't measured whether readers can tell the difference.

The mail briefing runs every morning. I haven't measured the time it saves either.

## What I'd do differently

I'd save good samples as I went along. Most of mine are from before AI could write, and some are more than ten years old. The more you write with AI, the harder it gets to find something you wrote without it.
