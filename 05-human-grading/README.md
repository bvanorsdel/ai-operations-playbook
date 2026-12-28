# The perfect score that hid the problem

**For:** anyone about to put AI-written words in front of customers.

## The problem

An AI was writing first-contact messages, and I wanted to know whether they were good enough to send under a real person's name.

## What I decided, and why

I read and graded every message myself, all 296 of them. An automatic score can tell you whether a message follows the rules. It can't tell you whether you'd be embarrassed to send it.

I used separate grades for "this is untrue" and "this is true, but I wouldn't send it", because they have different causes and different fixes. I also left room for notes.

## What happened

All 296 passed. Not one untrue statement, and none that I marked as unsendable. If I'd only looked at the score, I'd have moved on.

The notes and my own comments said something else. I kept running into the same closing lines, things like "worth exploring?" and "on your radar?". So I had them counted, and 287 of the 296 messages contained one of those stock phrases or something close to it.

The AI wasn't being lazy. My own instructions had offered those phrases as examples of what works, and it followed them almost every time.

Each message was fine by itself. Together they sounded like a machine.

## How to run your own

1. Put your messages in a sheet like [this one](sample/messages.csv).
2. Give your graders the [one-page guide](grading-guide.md).
3. Start the grading page. It runs on your own computer and sends nothing out. Open the address it prints, all of it: the last part is a key that keeps other people on the same computer out.

   ```
   python grade.py sample/messages.csv
   ```

4. Check whether they all sound the same.

   ```
   python sameness.py sample/messages.csv
   ```

   ```
      6 of 12  worth a quick look
      4 of 12  is this on your radar
   ```

![The grading page, showing one message, four grade buttons and a notes box](sample/grading-page.png)

The sample messages are made up, with the same flaw built in.

## What it changed

The stock phrases came out of the instructions. The first five messages written afterward had none of them, though five messages don't prove much.

The lessons apply to anything an AI writes for customers:

- Read the notes before the score.
- Check the whole set for sameness, as well as each item.
- When something is off, look at your own instructions before blaming the AI.

## What I'd do differently

I'd run a sameness check first. It takes a second, and it might have shown me the problem before I read a single message. I added one to this version for that reason. It only catches exact wording, so it would have missed some of what I found by reading.

I was also the only grader. A second person would have told me which objections were real problems and which were just my taste.
