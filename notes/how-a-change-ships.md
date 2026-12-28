# How a change ships

People call this a dark software factory, after the factories that run with the lights off. In the [strict version](https://simonwillison.net/2026/Jan/28/the-five-levels/), a description of the product goes in, software comes out, and people stay out of the way.

Mine keeps the lights on in three places. AI agents do all of the writing and checking. A person decides what to build, what to accept, and what customers get.

```mermaid
flowchart TD
    A([A person decides what is worth building]) --> B[An agent checks that the request is true]
    B --> C[An agent writes a failing test, then the change]
    C --> D[A different company's AI reviews it]
    D --> E[More AI reviewers and automatic tests]
    E -->|Problems found| C
    E -->|All clear| F([A person approves it, alone or in a supervised batch])
    F --> G[It runs on a practice copy]
    G --> H([A person releases it to customers])
    H --> I[An agent confirms it works and records the proof]
```

## The steps that matter most

**Check the request first.** Requests are written from memory and are sometimes wrong. An agent once built a fix for a problem that had been described incorrectly. Now it labels each claim as confirmed, wrong or unknown before it writes anything.

**Done means seen working.** "The code is written" isn't done. "The code is approved" isn't done either. The task closes when someone or something has watched it work and saved the evidence.

**Approval has levels.** I approve some changes one at a time. For others I approve a supervised run, which checks each change against a risk list and brings the risky ones back to me. Releasing to customers became a separate step in December 2026, and only I can take it.

## When several agents work at once

Large jobs get split among agents that work at the same time, up to ten on the biggest ones. What I've learned:

- Split the work so no two agents touch the same file. Sorting out collisions afterward costs more than the time saved.
- Don't take an agent's word that it finished. The checks are run again by something other than the agent that did the work.
- One agent coordinates, following fixed steps. It uses judgment only when a step fails.
- Agents stop and wait for a person more than you'd expect. In one early run that took 14 hours, about 3 were real work, about 4 were lost to tool problems, and about 7 were spent waiting for me. So the first fix was getting those questions to my phone.

For three tasks or fewer I skip the coordinator, because coordinating isn't free.

[The tools for these steps](../06-factory-line/) are in this repo, including a small orchestrator that checks each agent's work itself.

## What this approach assumes

There's one decision maker. Nothing here settles a disagreement between two people. A larger team would need to add that, along with a second person who can approve.
