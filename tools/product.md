# Tools inside the product

Customers never see these names, but every order depends on them. For each one I had to answer two questions: what does it do for the customer, and what could an AI agent break with it?

| Tool | What it does in the product | What the AI may do on the live system |
|---|---|---|
| Supabase | Database and sign-in | Read. Every change needs my approval |
| Inngest | Carries each order through its steps | Look, never touch |
| Vercel | Runs the website and the back end | Read. A person releases |
| Anthropic, OpenAI, Google | The AI models that do the thinking | Reached through one shared entry point |
| Stripe | Card payments | Read. Changes need my approval, and it can never send money |
| SendGrid | Sends the emails | Nothing directly. The wording comes from stored templates |
| Cloudflare | Domains, backups, images and bot checks | Never delete a backup or loosen its rules |
| Upstash | Counts requests, so one visitor can't flood the site | Rarely needs to |
| PostHog | Shows how people use the product, without cookies | Read |

The product also uses several web research and contact-data services, which I haven't named.

## Supabase: a practice copy that's open, and a live one that isn't

There are two [Supabase](https://supabase.com) databases, one for practice and one that's live. The AI has three separate connections:

1. The practice database, where it can do anything without asking.
2. The live database, where it can only read. The database enforces that, so it doesn't depend on the AI behaving.
3. The live database with permission to write, which asks me every time.

At first, one connection reached both, and every question to the database needed my approval. Splitting it up made the live data safer, and everyday reading stopped interrupting me.

**One lesson about backups:** we rehearsed restoring the database, and it took just under 12 minutes. The rehearsal also showed that the backup didn't include the documents customers receive. Those now get their own daily copy. I wouldn't have known without trying it.

## Inngest: look, but don't touch

An order takes several minutes and many steps, and any step can fail. [Inngest](https://www.inngest.com) runs the steps in order, remembers which ones finished, and retries the one that failed. Without something like it, one failed step could mean starting the whole order over.

It's also where an AI could do real damage while trying to help. An agent looking into a stuck job might decide to run it again. In any system, running a half-finished job twice can do its work twice. So on the live system the AI can read every run, and it can't restart, cancel or send anything. If a fix needs one of those, it writes me the exact steps.

**Worth it when** a job takes longer than a web page can wait, or when half-finished work would cost you something.

## Vercel: approved isn't the same as released

[Vercel](https://vercel.com) runs the website and the back end. An approved change goes to the practice site first. Customers get it only when I release it, which became a separate step in December 2026. After each release, a script visits the real pages and raises an alarm if one doesn't answer.

The AI can see which settings exist but isn't allowed to read their values, because some of them are passwords. Undoing a release is also my decision, and we've rehearsed that too.

**Worth it when** you want every change to have a working practice site without looking after servers.

## Anthropic, OpenAI and Google: more than one model company

Every AI request in the product goes through one shared entry point. It records the cost, checks the answer and can switch to another company if the first one is down. No feature is allowed to depend on a single company with no way out.

The most useful rule is about bad answers. If a reply is incomplete or breaks a limit, it's rejected and tried again. We never trim it or fill in the gaps, because a repaired answer looks exactly like a good one.

## Cloudflare: a small job that matters to everyone

[Cloudflare](https://www.cloudflare.com) could go on the marketing page, since it manages the web addresses that marketing depends on. I keep it here because a mistake there breaks the product.

It holds the settings for our domains, the daily copy of customer documents, our public images and the check that keeps bots from signing up.

**Watch for:** Cloudflare can route traffic through its own network, which is helpful for a website and wrong for records that email depends on. What breaks depends on the record. In one common case, the mail still goes out but the receiving side can no longer confirm that it came from you, and nothing shows an error. Their [page on this](https://developers.cloudflare.com/dns/proxy-status/) says which records to leave alone. If your team sends email from its own domain, ask someone to check this.
