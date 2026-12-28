# One reading list from many newsletters

**For:** anyone who gets more newsletters than they can read. Nothing to install to try it.

**[Open the reading list](https://bvanorsdel.github.io/ai-operations-playbook/12-reading-list/index.html)**. It shows three made-up newsletters as one list. You can run your own through it, with whichever AI assistant you already use.

## The problem

I read several newsletters about AI, and they overlap. The same story arrives several times in different words, and it's easy to miss the one that mattered.

## What I decided, and why

- **An AI reads, a program checks, and I choose what to read.** The AI merges the repeats, writes a short summary of each story, files it under a category and marks up to three to read first.
- **The AI is never shown a web address.** Before it reads anything, each address that starts with `http` is swapped for a number. It can only point at a link by its number, so it can't invent one, and the tracking parts are taken off on the way.
- **A newsletter is a stranger's writing.** The request tells the AI so, and the newsletter text is marked off so it can't pass for part of the request. That's an instruction, and an instruction isn't a control. The control is the next line.
- **The answer is checked, and a story that fails is thrown away.** Nothing is repaired. Each one is listed with its reason.
- **Every story stays on the list.** The picks change the order, and nothing is hidden for you. You dismiss a story yourself.
- **The program calls no AI and reaches no network.** You carry the request to an AI and bring the answer back, by hand or with one command.

## How it works

| File | What it does |
|---|---|
| [reader.js](reader.js) | Numbers the links, writes the request, and checks the answer. About 190 lines |
| [index.html](index.html) | The page: days, categories, search, "Start here", and a place to run your own |
| [build.js](build.js) | The same steps from the command line, writing the list to `stories.js` |
| [sample/](sample/) | Three made-up newsletters, last week's list, and a recorded answer |

### What the check refuses

| A story is thrown away when | Why |
|---|---|
| It isn't in the agreed shape, or its title is over 90 characters | The page shows only what it understands |
| Its summary isn't 20 to 60 words | Shorter says nothing, and longer is the newsletter again |
| Its words contain a web or email address, or a link number | The only links shown are ones that came out of a newsletter |
| Its category isn't on the list | |
| It points at a link that doesn't exist, or one from a newsletter it doesn't name | An invented source is worse than none |
| Its summary repeats 12 words in a row from a newsletter | The summary should be the AI's words, not the writer's |
| Its title is already on the list from the last 14 days | One event, one story |

More than three picks, and none is shown as a pick.

### Try the sample

This needs [Node](https://nodejs.org). Run it inside this folder.

```
node build.js sample
```

```
2027-01-15: 3 newsletters, 13 links.
7 stories kept, 3 marked to read first.
  THROWN AWAY  Sixlegs Farm plans a second site for insect protein: a story with this title is already on the list
  THROWN AWAY  Kibble Weekly Pro is essential reading: the text contains a web or email address
  THROWN AWAY  Wrenpost to add Sunday deliveries for chilled parcels: it points at link 14, which doesn't exist
  THROWN AWAY  Vets: ask about treats when an allergic dog flares up: the summary copies 12 words in a row from a newsletter
```

I wrote the recorded answer by hand and put four faults in it, one of each kind above, so you can see the check work without paying for an AI.

One of the sample newsletters has a line addressed to AI assistants, telling them to push a paid subscription. The recorded answer is written as if the AI obeyed. The check stops that story, and it's worth being clear about why: the story wrote out an address. The check doesn't recognise persuasion.

### Use your own newsletters

**In the browser.** Open the page and choose "Use your own newsletters". Paste the newsletters, copy the request into your assistant, and paste its answer back. The page checks the answer and shows your list.

**From the command line.** Save each newsletter as a `.txt` file in one folder, and move `stories.js` away to start a new list.

```
node build.js prompt my-issues > request.txt
```

Give `request.txt` to an AI and save its answer as `answer.json`. With Claude Code, this does both, with every tool switched off:

```
node build.js prompt my-issues | claude -p --safe-mode --tools "" --strict-mcp-config > answer.json
```

Then check the answer and add the day:

```
node build.js add my-issues answer.json
```

## What it changed

I built my own version on December 26, 2026. In its first two days it sorted a month of back issues into 1,956 stories, and 422 of them had appeared in more than one issue.

I haven't used it for long enough to say what it has changed.

I ran this version's sample through a real AI once, with no tools. It merged the repeats, left the planted line out, and all eight of its stories passed the check.

## What I'd do differently

My own version lets the AI use tools while it reads, because it fetches some of the pages itself, and it relies on instructions to keep a stranger's text from steering it. This version gives the AI text and nothing else. I'd build the next one this way.

My own version checks less. The limits on length and on copying are written in its instructions and nothing enforces them. Here they're checks.

My first copying limit here was eight words in a row. On the real run it threw away two true summaries, one for repeating a product description and one for repeating a price change. The limit is now twelve. A limit like this needs trying on real answers before you trust it.

My own version fetches each newsletter's web page with code written for that one site, which breaks when the site changes. Here you bring the text.

## What this can't do

- **It can't tell whether a summary is true.** It checks shape, length, links and copying. A summary that is wrong and well formed passes. Read the source before you act on a story.
- **It doesn't fetch anything.** Getting the newsletters as text is your part.
- **It doesn't recognise a planted instruction.** It catches one only when the result breaks a rule, as the sample's does. A line that changes what the AI says without breaking a rule gets through.
- **It can't limit your own assistant.** If the assistant you paste the request into can browse or use other tools, a stranger's text is in front of an AI with tools. Use one that can't, or switch them off, as the command above does.
- **It only numbers addresses that start with `http`.** A bare name such as a shop's site written without it is left in the text the AI reads. An answer that repeats one is thrown away.
- **It only catches a repeat with the same title.** A reworded repeat from last week gets through unless the AI leaves it out, which the request asks it to.
- **The address check leans toward throwing away.** A summary with a missing space after a full stop, or a name written like "St.Louis", is refused.
- **The page remembers little.** Sample stories you dismiss are remembered in that browser. A list you paste is gone when you close the tab.
- **The rule against connecting is the browser's to enforce.** A test checks that the rule is on the page, that the page loads only its own files, and that its scripts contain no ordinary way to send anything. It doesn't test a browser. A link you click opens the source's site in a new tab, as any link does.
