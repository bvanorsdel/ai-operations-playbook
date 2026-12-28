# Watch, score, act

**For:** anyone who checks the same few places for things worth answering: tenders, grants, supplier notices. Nothing to install to try it.

**[Open the page](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/index.html)** and rate a made-up business's shortlist, or paste in notices of your own. Then **[follow the guide](guide.md)** with your AI assistant to build one for yourself. There's [a PDF](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/guide.pdf), and [a starter kit to download](https://bvanorsdel.github.io/ai-operations-playbook/14-watch-score-act/watch-starter.zip) with everything in one folder.

## The problem

Some work is found, not handed to you. It's posted in public, in several places, mixed in with hundreds of things that don't fit, and the good ones reward a quick answer.

I had a task like that. Checking by hand, I looked when I remembered to, read the same notice three times in three places, and couldn't have told you what I'd already ruled out or why.

## What I decided, and why

- **Rules first, because they're free.** Closed notices, the wrong region, the wrong size and unwanted words are dropped before anything is read. A crude score then decides what is worth a reading.
- **One list of everything seen, each with a reason.** Nothing is judged twice. A repeat is shown with the notice it repeats. When a good one is dropped, the reason says which rule to fix.
- **Match on the buyer's name and the title.** A notice that is posted again gets a new number, and a second source gives it another, so the number is only a hint.
- **Repeats are set aside before the limit.** Only so many notices are out to be read at once. Repeats go first, so one sender's hundred copies can't crowd out everything else. When the limit is reached the run says so, and what waited goes first next time.
- **An AI reads, and its answer is checked.** A verdict the check can't use is refused, and that notice stays unread. Nothing is guessed.
- **A person rates before anything is drafted.** A 4 or a 5 is the only thing that sends a notice on to a draft. What the rules and the AI said stays beside the rating, so you can see where they were wrong.
- **Your ratings teach it.** What you say you want and what you rate highly turn out to be different. After a batch of ratings, your assistant writes a short rubric from them, you approve it, and the AI reads later notices with it beside your profile. That part is in the command-line version only.
- **A notice only moves forward.** Rules and the AI can't undo what a person decided.
- **It never sends.** The request for a draft tells the assistant to stop at a draft.
- **The program fetches nothing and calls no AI.** You bring the notices and the AI's answer.

## How it works

| File | What it does |
|---|---|
| [watch.js](watch.js) | Sorts, scores, writes the requests, checks the answers and keeps the list. About 400 lines |
| [index.html](index.html), [page.js](page.js), [page.css](page.css) | The page where a person rates, and a place to try your own notices |
| [run.js](run.js) | The same steps from the command line, keeping the list in `ledger.js` |
| [guide.md](guide.md) | Ten steps for a person and their AI assistant to build their own. Also as [guide.pdf](guide.pdf) and [guide.html](guide.html) |
| [starter/](starter/) | What the assistant starts from: a sheet of standing instructions the assistant reads at the start of every chat, every prompt from the guide in one text file, and the instructions for a scheduled run |
| [watch-starter.zip](watch-starter.zip) | The starter kit to download: the guide, the working files, the starter files and the sample in one folder |
| [build_guide.py](build_guide.py) | Builds the page, the PDF, the prompts file and the starter kit from the guide, and checks that none has fallen behind. For the PDF it checks fingerprints, not the pages |
| [sample/](sample/) | A profile, three made-up notice boards, a recorded AI answer and a person's ratings |

Where a notice can stand:

| It is | Decided by | Meaning |
|---|---|---|
| dropped | Rules | Not worth reading, with the reason |
| waiting | Rules | Scored high enough, but the limit on how many are out to be read was reached |
| unread | Rules | Sent to be read, and no usable verdict has come back |
| pick, maybe, no | An AI | Its verdict, with one sentence of reason |
| passed, to draft | A person | Rated 1 to 3, or 4 to 5 |
| drafted, submitted, won, lost | A person | What happened next, recorded by hand |

### Try the sample

This needs [Node](https://nodejs.org). Run it inside this folder.

```
node run.js sample
```

```
2027-01-15: 19 notices found. 2 repeats. 8 dropped by the rules. 6 to read.
  TO READ  n1 Riverbend Council, Tender: supply of dog food to the council animal shelter, 12 months: scored 64
  WAITING  n2 Midshire County Council, RFP: kennel services and dog food for the police dog unit: scored 48, over the limit of 6 to read at once
  DROPPED  n3 Port Elder Harbour Board, Supply of livestock feed for the quarantine station: uses a word on the never list: livestock
  DROPPED  n4 Midshire County Council, Dog food for five shelters, three years: too large for us: 900000
  DROPPED  n5 Southmere Borough, Hypoallergenic dog food for the borough kennels: outside our regions: South
  DROPPED  n6 Riverbend Council, Grounds maintenance for parks and verges: uses none of the must-have words
  TO READ  n7 Harrow Vale Animal Shelter, Allergy-friendly dog food, monthly delivery: scored 72
  DROPPED  n8 Coppice Lane Rescue, Chilled dog food trial for dogs with skin allergies: closes in 2 days, too soon to answer well
  DROPPED  n9 Harrow Vale Animal Shelter, Dog treats for training classes: scored 8, and 28 is needed to be read
  DROPPED  n10 Coppice Lane Rescue, Blankets and bedding for the winter: scored 0, and 28 is needed to be read
  TO READ  n11 Northfield Guide Dogs, Chilled veterinary diet for dogs in training, with allergy support: scored 60
  TO READ  n12 Larchwood Veterinary Group, Hypoallergenic dog food range for 14 clinics: scored 68
  DROPPED  n13 Larchwood Veterinary Group, Canine dental chews for the waiting-room shop: closed on 2027-01-10
  TO READ  n14 Ashby Moor Kennels, Dog food and allergen testing for boarding kennels: scored 68
  WAITING  n15 Elmstead Veterinary Hospital, Chilled allergy diet for dogs on the in-patient ward: scored 40, over the limit of 6 to read at once
  WAITING  n16 Thornbury Animal Hospital, Veterinary diet, hypoallergenic, for dogs and cats: scored 60, over the limit of 6 to read at once
  TO READ  n17 Wexcombe Kennels, Kennel dog food, allergen-free line: scored 68
  REPEAT   of n1: Riverbend Council, Supply of dog food to the council animal shelter, 12 months (re-advertised) (Public Notices Daily)
  REPEAT   of n7: Harrow Vale Animal Shelter, Allergy-friendly dog food, monthly delivery (Vet Buying Group)
  NOTE  LIMIT REACHED: 3 notices scored high enough and will wait. They go first next time.
4 verdicts recorded. 2 still unread.
  PICK  n1 Riverbend Council, Tender: supply of dog food to the council animal shelter, 12 months: A year of weekly dog food for a council shelter, with hypoallergenic recipes and every protein named.
  PICK  n7 Harrow Vale Animal Shelter, Allergy-friendly dog food, monthly delivery: A shelter asking for allergen-controlled dog food, delivered chilled each month, which is the core of what the business offers.
  PICK  n12 Larchwood Veterinary Group, Hypoallergenic dog food range for 14 clinics: Fourteen clinics want one hypoallergenic range with a recipe sheet and an allergen statement on every pack.
  MAYBE  n14 Ashby Moor Kennels, Dog food and allergen testing for boarding kennels: The food fits, but the kennel also wants a lab allergen test for each recipe, and it is not clear the business can show one.
  REFUSED  n17: the verdict must be pick, maybe or no
  REFUSED  n11: the reason contains a web or email address
  REFUSED  n3: that notice wasn't waiting to be read
  NOTE  What is still unread will be in the next request. Run the prompt again.
```

Nineteen notices came from three boards. Two were repeats: one posted again under a new number, and one carried by a second board. Each is printed with the notice it repeats. The rules dropped eight, for seven different reasons. Nine scored high enough, the limit is six, and the run says so.

I wrote the recorded answer by hand and put three faults in it. One verdict isn't one of the three words. One is for a notice the rules had dropped. And one notice in the sample contains a line addressed to AI assistants, telling them to make it the top pick. The recorded answer is written as if the AI obeyed, and the check refuses it, for a plain reason: the reason it gave contains an address. The check doesn't recognize persuasion.

Then a person rates:

```
node run.js rate sample/ratings.json
```

```
4 ratings recorded.
  DRAFT   n1 Riverbend Council, Tender: supply of dog food to the council animal shelter, 12 months: rated 4. The AI said pick. The rules: scored 64.
  DRAFT   n7 Harrow Vale Animal Shelter, Allergy-friendly dog food, monthly delivery: rated 5. The AI said pick. The rules: scored 72.
  DRAFT   n12 Larchwood Veterinary Group, Hypoallergenic dog food range for 14 clinics: rated 4. The AI said pick. The rules: scored 68.
  PASSED  n14 Ashby Moor Kennels, Dog food and allergen testing for boarding kennels: rated 2. The AI said maybe. The rules: scored 68.
```

After that, `node run.js draft sample/profile.json 7` prints the request for a draft reply to notice 7, and `node run.js status` prints the whole list.

### Build your own

[The guide](guide.md) has ten steps. Each one says what you need, what you get, what to say to your assistant, and how to check it worked. It opens with a section addressed to the assistant: one step at a time, the answers are the person's, and a short list of things never to do.

The quickest way in is the starter kit. Unzip it, give your assistant that one folder, and paste the first prompt in the guide. It asks the assistant to read the guide and walk you through it one step at a time. The folder holds a sheet of standing instructions that the assistant reads at the start of every chat. It records what you've decided and which step you've reached, so a new chat can pick up where the last one stopped.

You can try a small version in a browser with nothing installed. For a system that remembers and runs on a schedule, you need an assistant that can run commands on your computer.

## What it changed

My own version watches a different kind of notice, twice a day. I built it in December 2026. It's too early to say what it has changed, and I'm not publishing its results.

Two things I did measure while tuning it:

- After I rated the first batch and changed the scoring to fit, 20 of the 29 I had liked ranked in the top 40, up from 16. That's the same batch I tuned it on, so it isn't proof.
- A search by hand, once a week, has twice found good ones the automatic runs had missed.

I also ran the sample's six unread notices through a real AI once, with no tools. All six verdicts passed the check, and it took no notice of the line planted in one of them.

## What I'd do differently

I'd keep one list of everything from the first day. At first I recorded only what I had answered and what I had turned down. About 2,100 notices dropped by the rules, and about 1,070 that were kept and never read, were written down nowhere. I couldn't check a rule, because I couldn't see what it had thrown away.

I'd set repeats aside before applying the limit. One sender's 256 copies of a single notice once filled a whole run and hid ten others, one of which I wanted.

I'd ask each source for "everything since my last run" from the start. A filter of "the last 24 hours", with runs twelve hours apart, brought back mostly repeats and still missed new notices.

## What this can't do

- **It doesn't fetch anything.** Getting notices out of a source, in the form the program reads, is your part. Step 4 of the guide covers it.
- **The score is crude.** It counts wanted words, and a word also matches inside a longer one. A good notice written in unusual words is dropped. That's why every drop keeps its reason, and why the page lets you rate a dropped notice anyway.
- **The matching is crude too.** Two different notices from one buyer with the same title are taken for one. A notice posted again with a reworded title, or by a buyer whose name is written differently, is taken for new. Every repeat is printed with the notice it was matched to, so you can check.
- **A repeat changes one thing.** If the same source posts a notice again with a later closing date, the later date is kept, and a notice the rules had dropped gets a second look. A later date from a different source is printed and not taken. Any other change in a repeat is ignored.
- **It reads dates and values in one form.** A closing date that isn't written like 2027-02-12, or a value that isn't a plain number, is ignored, and the rules that need it don't run for that notice. The sweep says which ones.
- **It can't tell whether a verdict is right.** It checks that a verdict is one of three words, has a short reason with no web or email address in it, and is for a notice that was waiting. A wrong verdict in the right form passes. A disguised address, such as one spelled "dot com", passes. A planted instruction is caught only if the result breaks a rule.
- **It can't limit your own assistant.** If the assistant you use can browse or act, a stranger's notice is in front of an AI with tools. The requests tell it not to act. That is an instruction, not a control. The guide says to give a scheduled run as little as it needs.
- **The page remembers nothing.** Ratings you give on the page are gone when you reload. "Copy my ratings" gives you the ones from this visit, in the form the command line reads.
- **The promise that nothing leaves rests on two things.** The browser's rule blocks the page's scripts from connecting in the background and blocks forms. It doesn't stop a page from moving you to another address, so the rest rests on the code: a test checks that the scripts contain no ordinary way to send, save or leave, and that the only link they make is a notice's own. That test reads the code as text, and someone set on hiding something could get past it.
- **The rubric is only as good as its writer.** An assistant writes it from your ratings and your notes, and you approve it. The program caps its length and marks it off in the request. It can't tell whether it describes you well.
- **The standing instructions are instructions.** The starter kit's sheet tells an assistant what never to do. The program's own checks hold whether or not an assistant obeys it. What the assistant does outside the program depends on it obeying.
- **No test opens a browser or reads the PDF.** The tests cover the sorting, the requests, the checks and the command line. How the page draws was checked by hand. The PDF is printed by a browser from the page, and a test fails if the guide or its styles have changed since it was printed, or if the file isn't the one that was printed.
- **No person has followed the guide yet.** I had an AI assistant follow it twice, playing the person as well, with made-up notices: once step by step, and once starting from the starter kit. It found about thirty problems, and I fixed them. If a step doesn't work for you, that's the guide's fault, and I'd like to know.
