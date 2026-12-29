# Crawlers, and what blocking each one does

Checked against the owners' documentation on 29 December 2026. Names and rules change, so follow the link before advising a client to change robots.txt.

| Crawler | Owner | What it is for | If you block it |
|---|---|---|---|
| Googlebot | Google | Search, including AI Overviews and AI Mode | The page drops out of Google Search |
| Google-Extended | Google | Gemini training and grounding | No effect on Google Search |
| Bingbot | Microsoft | Bing | The page drops out of Bing |
| OAI-SearchBot | OpenAI | ChatGPT search | The site is not shown in ChatGPT search answers, though a plain link can still appear |
| GPTBot | OpenAI | Model training | Content is kept out of training |
| ChatGPT-User | OpenAI | A page a user asks for | robots.txt may not apply, because a person asked |
| Claude-SearchBot | Anthropic | Claude search | Visibility in Claude's search results may fall |
| Claude-User | Anthropic | A page a user asks for | Claude cannot open the page for that user |
| ClaudeBot | Anthropic | Model training | Future content is kept out of training |
| PerplexityBot | Perplexity | Perplexity search | The page's text is not indexed |
| Perplexity-User | Perplexity | A page a user asks for | Generally ignores robots.txt |

Documentation:

- OpenAI: https://developers.openai.com/api/docs/bots
- Anthropic: https://support.claude.com/en/articles/8896518
- Perplexity: https://docs.perplexity.ai/docs/resources/perplexity-crawlers
- Google: https://developers.google.com/search/docs/fundamentals/ai-optimization-guide

## robots.txt in three rules

1. A crawler obeys the group with its own name and ignores the `*` group completely.
2. Inside a group, the longest matching rule wins, whatever the order. On a tie, allow wins.
3. A missing robots.txt means everything is allowed. A server error can mean nothing is.
