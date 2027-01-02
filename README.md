# AI Buyer Visibility Auditor

**Ask ChatGPT for a supplier twice and you get two different lists. This Claude Skill measures how often buyers really hear your name, with the error margin attached.**

[![The auditor showing that 2 of 6 answers means anywhere from 10% to 70%](docs/demo.png)](https://ratinsharma.github.io/claude-ai-buyer-visibility-auditor/)

**[Try the demo](https://ratinsharma.github.io/claude-ai-buyer-visibility-auditor/)**: move a slider and see how many AI answers it takes before the number means anything.

In a [SparkToro study of 2,961 runs](https://sparktoro.com/blog/new-research-ais-are-highly-inconsistent-when-recommending-brands-or-products-marketers-should-take-care-when-tracking-ai-visibility/), ChatGPT and Google gave the same list of brands twice less than 1 time in 100. So a score out of ten from one run of each question is mostly noise. So is most of last month's "improvement".

## What you get

**1. Can AI tools read your page?**

```bash
python scripts/check_page.py https://example.com/pricing --expect "from €49 a month"
```

Checks nine crawlers against your robots.txt, using the official matching rules, and shows what your page says before any JavaScript runs. It separates **search crawlers** from **training crawlers**. Blocking `GPTBot` is a policy choice. Blocking `OAI-SearchBot` takes you out of ChatGPT search answers.

**2. How often are you named?**

```text
| Tool    | Named                                | Own site cited                      |
| ChatGPT | 2/6 (33.3%, likely 9.7% to 70.0%)    | 1/6 (16.7%, likely 3.0% to 56.4%)   |
```

That wide range is the point: it shows what six answers can and cannot tell you. Questions that contain your own name are left out, look-alike names and domains do not count, and a change is only called a change when the numbers support it.

**3. What should you fix?** One page, chosen from the reasons rivals are cited instead of you. If you have no first-hand proof, it says so and does not write filler.

## Claude judges. Code counts.

Scripts read robots.txt, count names and links, and work out the ranges. Claude reads what the answers say about you, compares your page with the ones that win, and writes the report. A final check flags any figure or quote in the report that is not in the evidence.

## Install

```bash
npx skills add Ratinsharma/claude-ai-buyer-visibility-auditor
```

Then say: **"Why does ChatGPT recommend our competitor?"** or **"Are we blocking AI crawlers?"** The scripts use only the Python 3.9 standard library. The install command above needs Node. Checking a live URL needs a network. The tests do not.

## Does it work?

[What was tested, and what was not](EVALUATION.md). The automated tests need no network, and the interval calculations match published reference values.

## Limits

- It cannot see whether a page is indexed or ranked. Use Google Search Console for that.
- A firewall can block a crawler that robots.txt allows. Only your server logs show that.
- `llms.txt` is not on the list, because [Google says it neither helps nor hurts](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).
- It does not promise rankings, and it does not recommend bought links.

[MIT](LICENSE). Built with Claude by [Ratin Sharma](https://github.com/Ratinsharma).
