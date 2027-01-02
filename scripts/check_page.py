#!/usr/bin/env python3
"""Check whether search and AI crawlers may read a page, and what they find there.

    python scripts/check_page.py https://example.com/pricing --expect "from €49 a month"
    python scripts/check_page.py https://example.com/ --html page.html --robots robots.txt

Reads the page the way a simple crawler does: one request, no JavaScript.
Each check is pass, fail or unknown. It cannot tell whether a page is indexed,
ranked or cited. For Google, use URL Inspection in Search Console.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import Request, urlopen

AGENT = "Mozilla/5.0 (compatible; ai-buyer-visibility-auditor; +https://github.com/Ratinsharma/claude-ai-buyer-visibility-auditor)"
# What each crawler is for, from its owner's documentation. Blocking a training crawler is a policy choice, not a visibility fault.
CRAWLERS = [
    ("Googlebot", "search", "Google Search, including AI Overviews and AI Mode"),
    ("Bingbot", "search", "Bing"),
    ("OAI-SearchBot", "search", "ChatGPT search"),
    ("Claude-SearchBot", "search", "Claude search"),
    ("PerplexityBot", "search", "Perplexity"),
    ("Claude-User", "visit", "pages a Claude user asks for"),
    ("GPTBot", "training", "OpenAI model training"),
    ("ClaudeBot", "training", "Anthropic model training"),
    ("Google-Extended", "training", "Gemini training and grounding; no effect on Google Search"),
]


# ---------- robots.txt, following RFC 9309 ----------
def robots_groups(text):
    groups, agents, open_group = {}, [], False
    for line in text.lstrip("\ufeff").splitlines():
        field, sep, value = line.split("#", 1)[0].partition(":")
        field, value = field.strip().lower(), value.strip()
        if not sep:
            continue
        if field == "user-agent":
            if not open_group:
                agents = []
            open_group = True
            agents.append(value.lower())
            groups.setdefault(value.lower(), [])
        elif field in ("allow", "disallow"):
            open_group = False
            if value:
                for agent in agents:
                    groups[agent].append((field == "allow", value))
    return groups


def allowed(groups, agent, path):
    """The longest matching rule wins, and allow wins a tie. Python's own parser uses the first match instead."""
    rules = groups.get(agent.lower())
    if rules is None:
        rules = groups.get("*", [])
    best = (-1, True, "")
    for allow, rule in rules:
        pattern = "".join(".*" if c == "*" else re.escape(c) for c in unquote(rule).removesuffix("$")) + ("$" if rule.endswith("$") else "")
        if re.match(pattern, unquote(path)):
            best = max(best, (len(rule), allow, rule))
    return best[1], best[2]


# ---------- page ----------
class Page(HTMLParser):
    SKIP = {"script", "style", "noscript", "template", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title, self.h1, self.text, self.canonical, self.robots, self.ld = "", [], [], [], [], []
        self.stack, self.grab = [], None

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag in self.SKIP:
            self.stack.append(tag)
            if tag == "script" and a.get("type", "").lower() == "application/ld+json":
                self.grab = "ld"
                self.ld.append("")
        elif tag == "title" and not self.title and not self.stack:
            self.grab = "title"
        elif tag == "h1":
            self.grab = "h1"
            self.h1.append("")
        elif tag == "link" and "canonical" in a.get("rel", "").lower().split():
            self.canonical.append(a.get("href", ""))
        elif tag == "meta" and a.get("name", "").lower() in ("robots", "googlebot"):
            self.robots.append(a.get("content", "").lower())

    def handle_endtag(self, tag):
        if self.stack and tag == self.stack[-1]:
            self.stack.pop()
        if tag in ("script", "title", "h1"):
            self.grab = None

    def handle_data(self, data):
        if self.grab == "ld":
            self.ld[-1] += data
        elif self.grab == "title":
            self.title += data
        elif not self.stack:
            if self.grab == "h1":
                self.h1[-1] += data
            self.text.append(data)


CHALLENGE = re.compile(r"client challenge|just a moment|attention required|verify(ing)? (that )?you are (a )?human|are you a robot|access denied", re.I)
flat = lambda s: re.sub(r"\s+", " ", s).strip()


def check(url, html, robots, headers=None, expect=(), robots_status=200):
    page, results = Page(), []
    page.feed(html)
    add = lambda name, state, detail: results.append({"check": name, "result": state, "detail": detail})
    path = urlsplit(url).path or "/"
    path += "?" + urlsplit(url).query if urlsplit(url).query else ""
    if robots is None:
        state = "fail" if robots_status >= 500 else "unknown"
        add("robots.txt", state, f"could not be read (status {robots_status}); a server error can make crawlers treat the whole site as closed")
    else:
        groups = robots_groups(robots)
        for agent, use, what in CRAWLERS:
            ok, rule = allowed(groups, agent, path)
            state = "pass" if ok else "fail" if use == "search" else "note"
            why = f" by rule {rule!r}" if rule else ""
            tail = "" if ok or use == "search" else " This is a policy choice, not a visibility fault." if use == "training" else " Claude cannot open the page when a user asks for it."
            add(f"{agent} may read it", state, f"{'allowed' if ok else 'blocked'}{why}. Used for {what}.{tail}")
    rules = ",".join(page.robots + [v.lower() for k, v in (headers or {}).items() if k.lower() == "x-robots-tag"])
    if re.search(r"\b(noindex|none)\b", rules):
        add("Can be indexed", "fail", f"the page says {rules!r}")
    else:
        add("Can be indexed", "pass", "no noindex on the page. This does not show that it is indexed")
    blocked = re.search(r"\bnosnippet\b|max-snippet:\s*0\b", rules)
    add("Can show a snippet", "fail" if blocked else "pass", f"the page says {rules!r}" if blocked else "no snippet limit of zero found")
    title, words, text = flat(page.title), len(flat(" ".join(page.text)).split()), flat(" ".join(page.text)).casefold()
    add("Title", "pass" if title else "fail", title or "missing")
    heads = [flat(h) for h in page.h1 if flat(h)]
    add("One main heading", "pass" if len(heads) == 1 else "fail", "; ".join(heads) or "no H1 text without JavaScript")
    add("Text without JavaScript", "fail" if words < 50 else "pass", f"{words} words in the HTML as sent"
        + (". The main text probably needs JavaScript, which some AI crawlers may not run" if words < 50 else ""))
    for phrase in expect:
        found = flat(phrase).casefold() in text
        add(f"Says {phrase!r}", "pass" if found else "fail", "in the HTML as sent" if found else "not in the HTML as sent, so a crawler that skips JavaScript will miss it")
    canon = [urljoin(url, c) for c in page.canonical if c]
    if len(set(canon)) > 1:
        add("Canonical", "fail", "more than one: " + ", ".join(canon))
    elif canon:
        same = canon[0].rstrip("/") == url.split("#")[0].rstrip("/")
        add("Canonical", "pass" if same else "note", canon[0] + ("" if same else " is a different address; check that this is intended"))
    else:
        add("Canonical", "note", "none; search engines will choose one")
    for n, block in enumerate(page.ld, 1):
        try:
            data = json.loads(block)
            kinds = sorted({str(d.get("@type")) for d in (data if isinstance(data, list) else data.get("@graph", [data])) if isinstance(d, dict)})
            add(f"Structured data {n}", "pass", "valid JSON: " + ", ".join(kinds) + ". Check that each value matches the visible text")
        except (ValueError, AttributeError) as error:
            add(f"Structured data {n}", "fail", f"not valid JSON: {error}")
    return {"url": url, "results": results}


def is_challenge(html):
    """A short page that asks for proof of being human is not the page we came for, even when the server says all is well."""
    page = Page()
    page.feed(html)
    text = flat(" ".join(page.text))
    return len(text.split()) < 50 and bool(CHALLENGE.search(page.title + " " + text))


def fetch(url):
    try:
        with urlopen(Request(url, headers={"User-Agent": AGENT}), timeout=20) as r:
            return r.status, dict(r.headers), r.read(5_000_000).decode(r.headers.get_content_charset() or "utf-8", "replace"), r.url
    except HTTPError as e:
        return e.code, dict(e.headers), None, url


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--expect", action="append", default=[], help="a phrase buyers need, such as a price; repeat as needed")
    ap.add_argument("--html", help="a saved copy of the page source, instead of a request")
    ap.add_argument("--robots", help="a saved robots.txt, instead of a request")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    if urlsplit(args.url).scheme not in ("http", "https") or not urlsplit(args.url).hostname:
        print("Cannot check this: give a full address, such as https://example.com/pricing", file=sys.stderr)
        return 2
    try:
        headers, final, status = {}, args.url, 200
        if args.html:
            html = Path(args.html).read_text(encoding="utf-8", errors="replace")
        else:
            code, headers, html, final = fetch(args.url)
            if html is None:
                raise OSError(f"the page answered with status {code}. That may be a firewall blocking this script, not search engines")
            if is_challenge(html):
                raise OSError("the site sent a bot check instead of the page. Save the page source from a browser and use --html and --robots")
        if args.robots:
            robots = Path(args.robots).read_text(encoding="utf-8", errors="replace")
        elif args.html:
            robots, status = None, 0
        else:
            status, _, robots, _ = fetch(urljoin(final, "/robots.txt"))
            robots = "" if robots is None and 400 <= status < 500 else robots  # RFC 9309: no file means no rules
    except (OSError, URLError) as error:
        print(f"Cannot check this: {error}", file=sys.stderr)
        return 2
    report = check(final, html, robots, headers, args.expect, status)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"# {report['url']}\n\n| Check | Result | Detail |\n|---|---|---|")
        for r in report["results"]:
            print(f"| {r['check']} | {r['result']} | {r['detail'].replace('|', '/')} |")
    return 1 if any(r["result"] == "fail" for r in report["results"]) else 0


if __name__ == "__main__":
    sys.exit(main())
