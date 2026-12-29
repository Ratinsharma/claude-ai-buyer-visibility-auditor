#!/usr/bin/env python3
"""Count how often saved AI answers name and cite a brand, and how sure that count is.

    python scripts/score_answers.py answers/ --brand brand.json
    python scripts/score_answers.py november/ --earlier october/ --brand brand.json

One file per answer. Start each with three lines, then a blank line, then the
answer exactly as the tool gave it, with its links:

    engine: ChatGPT
    question: q1
    run: 1

AI tools rarely give the same list twice, so one answer is an anecdote. The
script reports the share of runs with a 95% interval (Wilson), and only calls a
change real when the interval for the difference excludes zero (Newcombe).
Questions that contain the brand's own name are kept out of the headline rate:
an answer to "is Acme any good?" always names Acme.
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from math import sqrt
from pathlib import Path
from urllib.parse import urlsplit

URL = re.compile(r"https?://[^\s<>\"')\]]+", re.I)
Z = 1.959964
ALL = "All tools"


def wilson(hits, n):
    if not n:
        return (0.0, 1.0)
    p, d = hits / n, 1 + Z * Z / n
    mid, half = (p + Z * Z / (2 * n)) / d, Z * sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return (max(0.0, mid - half), min(1.0, mid + half))


def difference(h1, n1, h2, n2):
    """Later minus earlier, with Newcombe's interval."""
    p1, p2 = h1 / n1, h2 / n2
    (l1, u1), (l2, u2) = wilson(h1, n1), wilson(h2, n2)
    gap = p2 - p1
    return gap, gap - sqrt((p2 - l2) ** 2 + (u1 - p1) ** 2), gap + sqrt((u2 - p2) ** 2 + (p1 - l1) ** 2)


def named(text, company):
    """Sentences that name the company. Longer look-alike names listed in not_names do not count."""
    text = URL.sub(" ", text)
    for other in company.get("not_names", []):
        text = re.sub(rf"(?<!\w){re.escape(other)}(?!\w)", " ", text, flags=re.I)
    flags = 0 if company.get("case_sensitive") else re.I
    pattern = re.compile("|".join(rf"(?<!\w){re.escape(n)}(?!\w)" for n in company["names"]), flags)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if pattern.search(s)]


def cited(text, company):
    """Links to the company's own domain or a subdomain of it. notacme.com is not acme.com."""
    hits = []
    for url in URL.findall(text):
        host = (urlsplit(url).hostname or "").lower()
        if any(host == d.lower() or host.endswith("." + d.lower()) for d in company.get("domains", [])):
            hits.append(url.rstrip(".,;:"))
    return hits


def read_answers(folder):
    answers, seen = [], {}
    for file in sorted(p for p in Path(folder).rglob("*") if p.suffix in (".md", ".txt")):
        head, _, body = file.read_text(encoding="utf-8-sig").replace("\r\n", "\n").partition("\n\n")
        meta = {k.strip().lower(): v.strip() for k, _, v in (line.partition(":") for line in head.splitlines())}
        missing = [k for k in ("engine", "question", "run") if not meta.get(k)]
        if missing:
            raise ValueError(f"{file}: add {', '.join(missing)} at the top")
        if not body.strip():
            raise ValueError(f"{file}: the answer is empty. If the tool refused, save what it said.")
        place = (meta["engine"], meta["question"], meta["run"])
        if place in seen:
            raise ValueError(f"{file} and {seen[place]} are both {' / '.join(place)}. Give each run its own number.")
        seen[place] = file
        answers.append({"file": str(file), "engine": meta["engine"], "question": meta["question"], "run": meta["run"], "text": body})
    if not answers:
        raise ValueError(f"{folder}: no .md or .txt answers found")
    return answers


def rate(hits, n):
    low, high = wilson(hits, n)
    return {"hits": hits, "runs": n, "percent": round(100 * hits / n, 1) if n else None,
            "low": round(100 * low, 1), "high": round(100 * high, 1)}


def score(answers, setup):
    brand, questions = setup["brand"], setup["questions"]
    unknown = sorted({a["question"] for a in answers} - set(questions))
    if unknown:
        raise ValueError(f"brand.json does not list question(s) {', '.join(unknown)}")
    open_ids = {q for q, text in questions.items() if not named(text, brand)}
    rows = []
    for a in answers:
        rows.append(a | {"named": named(a["text"], brand), "cited": cited(a["text"], brand),
                         "rivals": [r["names"][0] for r in setup.get("rivals", []) if named(a["text"], r)]})
    engines, detail, rivals = {}, defaultdict(dict), {}
    tools = sorted({r["engine"] for r in rows})
    for engine in tools + [ALL] * (len(tools) > 1):
        mine = [r for r in rows if engine in (r["engine"], ALL) and r["question"] in open_ids]
        engines[engine] = {"named": rate(sum(bool(r["named"]) for r in mine), len(mine)),
                           "cited": rate(sum(bool(r["cited"]) for r in mine), len(mine))}
        rivals[engine] = {x["names"][0]: rate(sum(x["names"][0] in r["rivals"] for r in mine), len(mine)) for x in setup.get("rivals", [])}
        for q in questions:
            some = [r for r in rows if engine in (r["engine"], ALL) and r["question"] == q]
            if some:
                detail[engine][q] = {"text": questions[q], "in_headline": q in open_ids,
                                     "named": rate(sum(bool(r["named"]) for r in some), len(some)),
                                     "cited": rate(sum(bool(r["cited"]) for r in some), len(some))}
    return {"answers": len(rows), "different_texts": len({re.sub(r"\s+", " ", URL.sub("", r["text"])).strip() for r in rows}), "left_out_of_headline": sorted(set(questions) - open_ids), "engines": engines, "rivals": rivals,
            "questions": detail, "mentions_to_read": [{k: r[k] for k in ("file", "engine", "question", "run")} | {"sentences": r["named"]}
                                                      for r in rows if r["named"]],
            "pages_cited": sorted({u for r in rows for u in r["cited"]})}


def compare(earlier, later):
    """Compare each tool on the headline, then each question with all tools together."""
    pairs = {e: (earlier["engines"][e], later["engines"][e]) for e in later["engines"] if e in earlier["engines"]}
    whole = ALL if ALL in later["engines"] else next(iter(later["engines"]))
    if whole in earlier.get("questions", {}):
        pairs |= {f"{whole}, {q}": (earlier["questions"][whole][q], v) for q, v in later["questions"][whole].items()
                  if v["in_headline"] and q in earlier["questions"][whole]}
    out = {}
    for engine, (first, second) in pairs.items():
        out[engine] = {}
        for measure in ("named", "cited"):
            a, b = first[measure], second[measure]
            if not a["runs"] or not b["runs"]:
                continue
            gap, low, high = difference(a["hits"], a["runs"], b["hits"], b["runs"])
            out[engine][measure] = {"earlier": f"{a['hits']}/{a['runs']}", "later": f"{b['hits']}/{b['runs']}", "points": round(100 * gap, 1),
                                    "low": round(100 * low, 1), "high": round(100 * high, 1),
                                    "verdict": "went up" if low > 0 else "went down" if high < 0 else "no change shown"}
    return out


def markdown(report):
    show = lambda r: f"{r['hits']}/{r['runs']} ({r['percent']}%, likely {r['low']}% to {r['high']}%)" if r["runs"] else "no runs"
    out = [f"# AI answers: {report['answers']} read", ""]
    if report["left_out_of_headline"]:
        out += [f"Left out of the headline because the question names the brand: {', '.join(report['left_out_of_headline'])}.", ""]
    out += ["| Tool | Named | Own site cited |", "|---|---|---|"]
    out += [f"| {e} | {show(v['named'])} | {show(v['cited'])} |" for e, v in report["engines"].items()]
    out += ["", "## Rivals named, same answers", ""]
    for engine, group in report["rivals"].items():
        ranked = sorted(group.items(), key=lambda kv: -(kv[1]["hits"]))
        out.append(f"- {engine}: " + "; ".join(f"{n} {show(r)}" for n, r in ranked))
    out += ["", "## By question", ""]
    for engine, group in report["questions"].items():
        out += [f"- {engine} {q}: named {show(v['named'])}{'' if v['in_headline'] else ' [names the brand]'}: {v['text']}" for q, v in group.items()]
    if "change" in report:
        out += ["", "## Change since the earlier set", ""]
        for engine, group in report["change"].items():
            out += [f"- {engine} {m}: {c['earlier']} to {c['later']}, {c['points']:+} points (likely {c['low']:+} to {c['high']:+}): {c['verdict']}"
                    for m, c in group.items()]
        out.append("- Several comparisons are shown. When you look at many, one will seem to move by chance now and then, so test a surprise again before acting on it.")
    thin = sorted({f"{e} {q}" for e, g in report["questions"].items() for q, v in g.items() if v["named"]["runs"] < 10})
    out += ["", "## Limits", "", "- Each range is a 95% interval.", "- The intervals treat runs as independent. Runs of one question are alike, so the headline is less certain than it looks."]
    if report["different_texts"] < report["answers"] / 2:
        out.append(f"- Only {report['different_texts']} different texts in {report['answers']} answers. Real answers rarely repeat word for word, so check that these are complete and unedited.")
    if thin:
        out.append(f"- Fewer than 10 runs: {', '.join(thin)}. Treat these as examples, not rates.")
    out += ["- Being named is not being recommended. Read each sentence below before calling it good news.", "", "## Sentences that name the brand", ""]
    out += [f"- {m['engine']} {m['question']} run {m['run']}: {s}" for m in report["mentions_to_read"] for s in m["sentences"]]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("answers", help="folder of saved answers")
    ap.add_argument("--brand", required=True, help="JSON with brand, rivals and questions; see assets/brand.example.json")
    ap.add_argument("--earlier", help="folder of answers to the same questions, saved earlier")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        setup = json.loads(Path(args.brand).read_text(encoding="utf-8-sig"))
        report = score(read_answers(args.answers), setup)
        if args.earlier:
            before, after = read_answers(args.earlier), read_answers(args.answers)
            if {a["question"] for a in before} != {a["question"] for a in after}:
                raise ValueError("the two sets do not answer the same questions, so they cannot be compared")
            report["change"] = compare(score(before, setup), report)
    except (OSError, ValueError, KeyError) as error:
        print(f"Cannot score this: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False) if args.json else markdown(report), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
