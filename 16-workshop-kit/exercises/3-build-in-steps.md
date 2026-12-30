# Exercise 3: build in steps, then confirm the key numbers

**20 minutes. Three requests, and you read what comes back after each one.**

You're building a one-page summary of the client's year. Don't ask for it in one request. Ask for one part, read it, correct it, and tell the AI what you changed and why. Then ask for the next part.

Start a new conversation with your assistant, so that it has only what you give it now.

This client is invented, so use the files as they are. With a real client you'd use the copies with the client taken out.

## Request 1: the published books (5 minutes)

Give it document 1, `1-income-statement-2025.csv`, with these words:

```
From this income statement only, make a table with five rows: sales, total
cost of goods sold, gross profit, total operating expenses and operating
profit. Beside each figure, name the line of the document it came from.
Check that the document's own totals add up, and show your sums.
```

Read the table. Find each of the five figures in the document yourself.

## Request 2: the owner's own books (7 minutes)

Give it document 3, `3-owners-books-jan-nov-2025.csv`, and document 4, the email, with these words:

```
Here are the owner's own books, and an email from the owner. Add a second
column to the table from the owner's own books. At the top of each column,
put the period it covers and the set of books it comes from. Don't combine
the two columns, and don't adjust either one.
```

Before you go on, check three things:

- Do the headings of the two columns match your table from exercise 1?
- For every figure in the second column, which line of the owner's books did it come from? Find each one yourself.
- Did it do anything you didn't ask for?

If it did, tell it what to undo and why.

## Request 3: what can't be compared (4 minutes)

```
List every reason these two columns can't be compared line for line.
For each reason, quote the words in a document or in the email that
tell you so. If a reason is your own inference, say so.
```

Find each quote in the documents yourself. A quote you can't find doesn't count.

## Confirm the key numbers, and keep the reasoning (4 minutes)

Pick the three figures your summary rests on. For each one, write down the figure, the document, and the line it came from.

| Figure | Document | Line |
|---|---|---|
| | | |
| | | |
| | | |

Copy the AI's answer to request 3 into your notes, under the three figures.

Last, write down what is still open: the questions you'd send back to the client before anyone builds on this.
