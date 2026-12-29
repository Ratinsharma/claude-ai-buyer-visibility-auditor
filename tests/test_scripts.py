"""Tests for the two scripts. No network. All companies are fictional."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_page as cp  # noqa: E402
import score_answers as sa  # noqa: E402

SETUP = json.loads((ROOT / "assets/brand.example.json").read_text())


def answer(text, engine="ChatGPT", question="q1", run="1"):
    return {"file": "f", "engine": engine, "question": question, "run": run, "text": text}


class Counting(unittest.TestCase):
    def count(self, *texts, **kw):
        return sa.score([answer(t, run=str(i), **kw) for i, t in enumerate(texts)], SETUP)["engines"]["ChatGPT"]

    def test_look_alike_name_and_domain_do_not_count(self):
        got = self.count("Try Tidewell Marine. https://nottidewell.example/x", "Try Tidewell. https://www.tidewell.example/plans.")
        self.assertEqual((got["named"]["hits"], got["cited"]["hits"]), (1, 1))

    def test_name_inside_a_link_or_word_does_not_count(self):
        self.assertEqual(self.count("See https://blog.example/tidewell-review", "Tidewellness is a spa")["named"]["hits"], 0)

    def test_question_that_names_the_brand_is_left_out(self):
        report = sa.score([answer("Tidewell is fine.", question="q3"), answer("Use Routely.")], SETUP)
        self.assertEqual(report["left_out_of_headline"], ["q3"])
        self.assertEqual((report["engines"]["ChatGPT"]["named"]["hits"], report["engines"]["ChatGPT"]["named"]["runs"]), (0, 1))

    def test_rival_spellings_count_once(self):
        report = sa.score([answer("Fleetnote, also written Fleet Note.")], SETUP)
        self.assertEqual(report["rivals"]["ChatGPT"]["Fleetnote"]["hits"], 1)

    def test_intervals_match_published_values(self):
        # Newcombe (1998), Statistics in Medicine 17: 81/263 and, for differences, 56/70 against 48/80.
        low, high = sa.wilson(81, 263)
        self.assertEqual((round(low, 4), round(high, 4)), (0.2553, 0.3662))
        gap, low, high = sa.difference(48, 80, 56, 70)
        self.assertEqual((round(gap, 4), round(low, 4), round(high, 4)), (0.2, 0.0524, 0.3339))

    def test_small_change_is_not_called_a_change(self):
        a, b = ({"engines": {"X": {"named": sa.rate(h, 10), "cited": sa.rate(0, 10)}}} for h in (3, 5))
        self.assertEqual(sa.compare(a, b)["X"]["named"]["verdict"], "no change shown")
        a, b = ({"engines": {"X": {"named": sa.rate(h, 60), "cited": sa.rate(0, 60)}}} for h in (12, 36))
        self.assertEqual(sa.compare(a, b)["X"]["named"]["verdict"], "went up")

    def test_each_question_is_compared_too(self):
        runs = lambda hits: sa.score([answer("Tidewell" if i < hits else "Routely", run=str(i)) for i in range(20)], SETUP)
        change = sa.compare(runs(1), runs(15))
        self.assertEqual({k: v["named"]["verdict"] for k, v in change.items()}, {"ChatGPT": "went up", "ChatGPT, q1": "went up"})

    def test_two_tools_get_a_combined_row(self):
        report = sa.score([answer("Tidewell"), answer("Routely", engine="Perplexity")], SETUP)
        self.assertEqual((report["engines"]["All tools"]["named"]["hits"], report["engines"]["All tools"]["named"]["runs"]), (1, 2))

    def test_repeated_text_is_reported(self):
        report = sa.score([answer("Same text", run=str(i)) for i in range(10)], SETUP)
        self.assertIn("Only 1 different texts in 10 answers", sa.markdown(report))

    def test_files_need_labels_and_unique_runs(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.md").write_text("engine: X\nquestion: q1\n\nText")
            with self.assertRaisesRegex(ValueError, "add run"):
                sa.read_answers(d)
            for name in ("a.md", "b.md"):
                Path(d, name).write_text("engine: X\nquestion: q1\nrun: 1\n\nText")
            with self.assertRaisesRegex(ValueError, "own number"):
                sa.read_answers(d)


class Robots(unittest.TestCase):
    def ask(self, text, agent, path="/pricing"):
        return cp.allowed(cp.robots_groups(text), agent, path)[0]

    def test_longest_rule_wins_whatever_the_order(self):
        self.assertTrue(self.ask("User-agent: *\nDisallow: /\nAllow: /pricing", "OAI-SearchBot"))

    def test_named_group_replaces_the_general_one(self):
        text = "User-agent: *\nDisallow: /\n\nUser-agent: GPTBot\nUser-agent: OAI-SearchBot\nDisallow: /admin"
        self.assertTrue(self.ask(text, "OAI-SearchBot"))
        self.assertFalse(self.ask(text, "PerplexityBot"))

    def test_longer_block_beats_a_later_shorter_allow(self):
        self.assertFalse(self.ask("User-agent: *\nDisallow: /pricing/old\nAllow: /pricing", "Googlebot", "/pricing/old"))

    def test_wildcard_end_mark_empty_rule_and_comment(self):
        self.assertFalse(self.ask("User-agent: *\nDisallow: /*.pdf$", "Googlebot", "/a/b.pdf"))
        self.assertTrue(self.ask("User-agent: *\nDisallow: /*.pdf$", "Googlebot", "/a/b.pdf?x=1"))
        self.assertTrue(self.ask("User-agent: *\nDisallow: # nothing", "Googlebot"))


class Pages(unittest.TestCase):
    HTML = "<html><head><title>Plans</title>{head}</head><body><h1>Plans</h1><p>" + "word " * 60 + "</p>{body}</body></html>"

    def results(self, head="", body="", robots="", html=None, **kw):
        report = cp.check("https://tidewell.example/plans", html or self.HTML.format(head=head, body=body), robots, **kw)
        return {r["check"]: r["result"] for r in report["results"]}

    def test_blocking_training_is_not_a_visibility_fault(self):
        got = self.results(robots="User-agent: GPTBot\nDisallow: /\nUser-agent: OAI-SearchBot\nDisallow: /")
        self.assertEqual((got["GPTBot may read it"], got["OAI-SearchBot may read it"]), ("note", "fail"))

    def test_noindex_in_page_or_header(self):
        self.assertEqual(self.results(head='<meta name="robots" content="noindex">')["Can be indexed"], "fail")
        self.assertEqual(self.results(headers={"X-Robots-Tag": "noindex"})["Can be indexed"], "fail")
        self.assertEqual(self.results(head='<meta name="robots" content="max-snippet:0">')["Can show a snippet"], "fail")

    def test_text_that_needs_javascript(self):
        html = "<html><head><title>x</title></head><body><div id=root></div><script>render('from €49')</script></body></html>"
        got = self.results(html=html, expect=["from €49"])
        self.assertEqual((got["Text without JavaScript"], got["Says 'from €49'"], got["One main heading"]), ("fail", "fail", "fail"))

    def test_structured_data(self):
        good, bad = '<script type="application/ld+json">{"@type":"Product"}</script>', '<script type="application/ld+json">{oops}</script>'
        got = self.results(head=good + bad)
        self.assertEqual((got["Structured data 1"], got["Structured data 2"]), ("pass", "fail"))

    def test_bot_check_is_not_graded_as_the_page(self):
        self.assertTrue(cp.is_challenge("<title>Just a moment...</title><body>Checking your browser</body>"))
        self.assertFalse(cp.is_challenge(self.HTML.format(head="", body="Access denied is an error our guide explains.")))

    def test_unreadable_robots_is_not_a_pass(self):
        page = self.HTML.format(head="", body="")
        self.assertEqual(cp.check("https://a.example/", page, None, robots_status=503)["results"][0]["result"], "fail")
        self.assertEqual(cp.check("https://a.example/", page, None, robots_status=0)["results"][0]["result"], "unknown")


class Commands(unittest.TestCase):
    def test_example_runs(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = sa.main([str(ROOT / "examples/answers"), "--brand", str(ROOT / "assets/brand.example.json")])
        self.assertEqual(code, 0)
        self.assertIn("likely", out.getvalue())


if __name__ == "__main__":
    unittest.main()
