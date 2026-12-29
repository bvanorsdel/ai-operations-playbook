# Marketing tools

I use AI to do the reading, the research and the first drafts. Anything that reaches another person waits for me.

| Tool | What I use it for | What the AI may do |
|---|---|---|
| Apollo | Finding the right people to contact | Search and build lists. Sending or buying needs my approval |
| lemlist | Sending cold email in small, separate groups | Read the results and draft. Launching, sending or adding people needs my approval |
| PostHog | Seeing which channel a visitor came from | Read |
| Google Search Console | Whether Google can find our pages | Read, and ask Google to look at a page again |
| Bing Webmaster Tools | The same, for Bing | Read, and submit pages |
| Talks.co | Matching with podcast hosts | Research shows. Each request we send needs my approval |
| F5Bot | Alerts when a phrase came up on Reddit | Stopped in November 2026. The story is below |

## Apollo, lemlist and PostHog: one set of numbers

Each audience gets its own group in [lemlist](https://www.lemlist.com), so I can tell which kind of buyer responds. The links in each group carry a tag, and [PostHog](https://posthog.com) reads the tag when somebody visits. That's how a sign-up gets traced back to the email that caused it.

Every Monday the AI collects the counts, and a script applies stop rules we agreed on in advance. [Example 4](../04-weekly-numbers/) is a version you can copy. That job can only read. It can't change a campaign, and it never looks up a customer in an outside tool.

**Watch for:** some sign-ups can't be traced, such as people who sign in with Google. Those are reported as unknown, because guessing would flatter whichever channel I like best.

## Google Search Console and Bing Webmaster Tools: no connector needed

Neither one has a direct connection to my AI tools, and they're still part of the routine.

- [Search Console](https://search.google.com/search-console) sends its data to PostHog, and the AI can read it there. For a single page, it uses a browser where I'm already signed in.
- [Bing Webmaster Tools](https://www.bing.com/webmasters) is read in the browser too. When it recommended a service called [IndexNow](https://www.indexnow.org), we added a small job that tells Bing which pages changed after each release. Google doesn't use IndexNow.

**Watch for old reports.** One Search Console report said that eight of our pages weren't on Google. Its "last updated" date hadn't moved in almost two weeks. Checked one at a time, all eight were there. Now the AI reads the date before it reads the number.

## Talks.co: a person has to be involved

[Talks.co](https://talks.co) matches podcast guests with hosts. The AI researches shows and suggests which ones fit. I sign in myself, and I approve each request we send. It's too early to say how well this works.

The wider lesson applies to any outreach: some podcast forms ask the guest to fill them in personally, or include a check for robots. Those stay with me. If a host asks for a person, they should get one.

## F5Bot: a good tool, and an experiment I stopped

[F5Bot](https://f5bot.com) emails you when a phrase you choose appears on Reddit. I wanted to find salespeople describing the problem my product solves. The AI sorted the alert emails each day. It never visited Reddit itself, because Reddit restricts automated access.

The tool did its job. In eight weeks it sent about 700 alerts. In the last five of those weeks, I didn't find one conversation worth joining. Many of the matches were other companies promoting themselves.

We had set a stop rule the day it started: fewer than three useful conversations across two weeks in a row, and it ends. The rule was met by mid-October. I ended it in mid-November, about a month late.

That drift is what a stop rule is meant to prevent. A rule also needs a date, and something that says out loud when it's been met. [The weekly page](../04-weekly-numbers/) does that.

What worked better was asking. One honest question, posted once, got replies from four salespeople. It was the most useful information the whole experiment produced.
