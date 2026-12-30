# A workshop kit: one hour on working with AI in steps

**For:** a team lead who wants to teach a small group the habits from [Teaching a team](../10-teaching-a-team/). No code needed.

I haven't run this workshop. I taught the main habits in it one person at a time, to three analysts, in about nine hours. This kit is a one-hour group session built on those habits. I wrote it in December 2026. The exercises are new, and the timings are my estimate.

## The problem

One-to-one teaching doesn't repeat by itself. Each analyst I taught had three sessions of about an hour, and a team lead may not have three hours for each person. In [Teaching a team](../10-teaching-a-team/) I said that next time I'd produce more material, so the firm could train the next analysts who join. This is that material.

## What I decided, and why

- **One hour, three exercises, the same order of work.** Sort what came in. Bring one document in and make it add up. Then build in steps and confirm the key numbers. It's the order on [the one-page sheet](../10-teaching-a-team/leave-behind.md).
- **Made-up documents with things to catch.** There are four documents from a made-up client. One has a total that doesn't add up. One set of books stops at November, where the accountant's covers the full year. The two sets of books also disagree, for reasons the client gives in an email. The exercises turn on whether the group notices.
- **A person checks what the AI produced.** The AI reads documents in and builds. A person compares its work with the documents. Each exercise says who does what.
- **Any AI assistant your firm allows.** The analysts I taught used Claude and ChatGPT. The kit needs an assistant that can read a spreadsheet file and a picture.
- **Nothing real goes in.** The session uses only the made-up documents. The first exercise still has people take the client out, because with real documents that step comes first and takes thought of its own.
- **A test adds up the answers.** Every figure in the leader's notes is worked out again from the documents each time the tests run, so the notes and the documents can't drift apart.

## What's in it

| File | What it's for |
|---|---|
| [agenda.md](agenda.md) | The hour, in five parts |
| [leaders-notes.md](leaders-notes.md) | What to set up, what to say, and the answers. Don't hand this one out |
| [exercises/](exercises/) | Three pages to hand out, one for each exercise, with the words to give the AI |
| [documents/](documents/) | The four documents the made-up client sent in: an income statement, a scanned balance sheet, the owner's own books and an email |
| [The one-page sheet](../10-teaching-a-team/leave-behind.md) | What people take away. It lives with the teaching example |
| [build_scan.py](build_scan.py), [scan-source/](scan-source/) | How the scanned page was drawn, and a typed copy of what is printed on it. You don't need these to run the workshop, and the typed copy gives exercise 2 away |

The client is Thistle & Paw, the made-up pet food business from [the map](../system-map/). Its owner, its address and every figure are invented.

## How to run it

1. **Do the three exercises yourself first**, with the assistant your team will use, and before you read the leader's notes. You'll see how it handles the scanned page.
2. **Find out your firm's rule on client documents and AI tools.** If there isn't one, settle that before you train anyone.
3. **Send each person the four files in the [documents folder](documents/).** Send the files themselves. A link to this repo would also hand over the leader's notes.
4. **Hand out one exercise page at a time, in order.** A later page hints at what an earlier one asks people to find, and exercise 3 uses the table from exercise 1.
5. **Hand out the one-page sheet at the end**, and ask each person to name one piece of their own work to try it on.

## What it changed

Nothing yet. I haven't run it, and nobody has told me they have.

What the original sessions changed is in [Teaching a team](../10-teaching-a-team/). That result is what the firm told me. I didn't measure it.

## What I'd do differently

I'd run it with two people before giving it to a group, and time each exercise. My guess is that the first and the third are tight.

## What this doesn't show

- **That it works.** Nobody has run it. The exercises were checked for right answers, and nobody has checked them for teaching.
- **A valuation.** The exercises end with a clean, labeled summary. They don't value the business, and nothing here is advice on how to value one.
- **Real documents.** A real client's papers are messier than four tidy files, and the scanned page is a drawing of a scan.
- **Your assistant.** Before this was published, the exercises were run once with Claude, in fresh conversations, using the words on the exercise pages. It read all twelve figures on the scanned page correctly, said in its first reply that two totals on the page differed, and changed nothing. In exercise 3 it left empty the rows the owner's books can't fill, and said why. With an assistant that does all of that, the exercise is the checking: people still confirm each figure and each sum themselves. One run with one assistant says nothing about yours, which is why step 1 above is to try it yourself.
- **The firm's own method.** This is based on my teaching, written down a year later, and the exercises are new. It isn't the firm's procedure, and the firm isn't named.
