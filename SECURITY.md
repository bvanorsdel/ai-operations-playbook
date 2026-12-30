# Security

This repo holds examples and templates. Nothing in it runs as a service, and every company, message and number in the samples is made up. A security problem can still matter here, because people copy these tools into their own set-up, and several of the pages run in your browser.

## Reporting a problem

Please report it privately, and not in a public issue: [report a vulnerability](https://github.com/bvanorsdel/ai-operations-playbook/security/advisories/new). GitHub sends the report only to me.

Tell me what you found, how I can see it happen, and what you think it puts at risk. I read every report and aim to reply within a week. If the problem is real I'll fix it, say in the repo what changed, and credit you if you'd like that.

## What I'd most like to hear about

- A guardrail in [02-guardrails](02-guardrails/) that lets through something its page says it stops.
- A way to make [the inbox assistant](09-inbox-assistant/) send mail, reach the network, or act on instructions written inside a message.
- A way to make one of the browser pages ([the board](11-shared-board/), [the reading list](12-reading-list/), [watch, score, act](14-watch-score-act/) or [the process worksheet](15-process-worksheet/)) send what you paste somewhere else, or run something from pasted text.
- A real secret or a real person's details committed by mistake.

Several pages already say where a control stops working. The inbox assistant's page, for example, says its test wouldn't catch someone who set out to hide a connection. A limit a page already states isn't a vulnerability, though I'd still like to hear of a better way to close it.

## What this covers

The code on the `main` branch of this repo. There are no releases, so the fix for a problem lands on `main`.

[SalesBriefAI](https://salesbriefai.com), the product, is a separate and private system. Nothing here is a copy of its code.

## How this repo is protected

- Every change to `main` goes through a pull request, and the tests must pass on Linux and Windows first. The rule has no bypass list, so it applies to me too.
- `main` can't be force-pushed or deleted.
- The test workflow can only read the repo. It pins each outside step to an exact commit, and Dependabot proposes the updates.
- GitHub scans every push for secrets and blocks one before it lands. CodeQL scans the code.
