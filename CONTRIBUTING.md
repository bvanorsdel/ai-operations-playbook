# Contributing

This is a record of how I work, so the examples follow my own set-up and my own mistakes. Corrections are welcome all the same, and I'd like to hear where something here didn't hold up for you.

## What helps most

- A link that's broken, or a page that says something the code doesn't do.
- A test that fails on your machine. Tell me your operating system and your Python version.
- A number that doesn't match [how it was counted](notes/evidence.md).
- A guardrail or check that lets through what its page says it stops. If it's a security problem, please [report it privately](SECURITY.md).

For anything bigger, such as a new example or a change to how a tool works, please [open an issue](https://github.com/bvanorsdel/ai-operations-playbook/issues/new/choose) before you write it. I may already have a reason for the way it is, and I'd hate for you to do the work twice.

## Running the tests

You need Python 3.11 or later. The tools use only Python's standard library, so there is nothing to install.

```
python run_tests.py
```

The browser examples also have tests that need [Node](https://nodejs.org). Without it those are skipped, and the run says how many.

## How a change lands

1. Make your change on a branch, in your own fork if you aren't me.
2. Open a pull request. The template asks what changed, why, and how you checked it.
3. The tests run on Linux and Windows, with Python 3.11 and 3.13. All four runs must pass.
4. I read it and merge it. Nobody can push to `main` directly, me included.

## A few house rules

- **Keep the samples made up.** No real companies, people, messages or numbers.
- **Say how a number was counted.** A new number in a page needs a line in [the evidence page](notes/evidence.md), and that line should say what the number doesn't prove.
- **Standard library only.** Please don't add a package. A tool that needs nothing installed is easier for someone to copy and trust.
- **Say where it stops working.** Each example says what it doesn't do. A change that adds a control should say what the control doesn't catch.
- **Plain words.** Many readers here lead teams and don't write code.

## Three files for search engines

`sitemap.xml` lists every page of [the site](https://bvanorsdel.github.io/ai-operations-playbook/), so a search engine can find them. A test fails when the list is out of date, and says how to rebuild it. `google9953a09a52bd555b.html` and `BingSiteAuth.xml` prove to Google and Bing that the site is mine. Please leave those two alone. If one goes missing, I lose that search engine's tools for this site.

## License

This repo is under the [MIT license](LICENSE). By sending a change you agree that it's offered under the same license.
