# Building a model with AI: the order of work

One page for analysts who build financial models from documents that clients send in. Keep it beside you until the order is a habit.

Written in December 2026. It's based on sessions I ran with three analysts about a year earlier, with some detail added. [The story behind it](README.md).

## Before you build

**1. Take the client out first.** Before a document goes to an AI tool, remove what identifies the client. Follow your firm's rule for this. If there isn't one, agree one before any document goes in, and do it the same way every time.

**2. Sort what came in.** Give every document one line:

| What it is | Which books | Period | How it arrived |
|---|---|---|---|
| Balance sheet, income statement, personal financial statement | Published, internal, or neither | The dates it covers | Excel, Word, PDF, fax or scan |

Keep published books and internal books in separate tables. If you need to compare them, do it on its own page, with each figure labeled.

**3. Bring in one document at a time.** Have the AI put each document into the same layout, under its label from step 2. For a fax or a scan, have the AI read the image into a table first.

**4. Make it foot and agree before you go on.** Each column adds up to its total. The balance sheet balances. A figure that appears in two documents is the same in both, or you know why it isn't. If something doesn't add up, go back to the document. If the AI misread it, correct it. If the document itself doesn't add up, ask the client. Never change a figure to make a total work. A statement can add up and still be wrong, with the wrong period or the wrong set of books, so check the labels from step 2 as well.

## While you build

**5. Build in steps.** Don't ask for the finished model in one request. Ask for one part. Read it, correct it, and tell the AI what you changed and why. Then ask for the next part. Each round should be better than the last, because of what the last one showed you.

**6. Confirm the key numbers against the documents.** You don't have to check every figure. Check the ones the result rests on, against the document each one came from. It takes far less time than building the model did.

**7. Keep the AI's reasoning.** When the tool shows how it reached a figure, copy that into your notes for the valuation. Write down the document and page the figure came from as well. The AI's explanation isn't proof, and someone will ask where a number came from.

## When a number looks wrong

Look at steps 2 to 4 before you look at the model. A figure from the wrong set of books, or a scan that was misread, carries through everything built on it.

## What stays with you

You still decide what the numbers mean, and what goes to a client.
