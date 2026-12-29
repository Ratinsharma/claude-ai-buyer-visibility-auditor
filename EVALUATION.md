# What was tested

December 2026. All companies are fictional. Runs used Claude Sonnet in separate sessions with the same files, tools and request. The only difference was the Skill. One person designed the tests and read the results, so treat them as a check, not proof.

## Did visibility improve? Two runs each

Eighty short saved answers across two tools and two months. The company was named in 9 of 30 answers, then 12 of 30: a rise that is too small to call. A look-alike company, a look-alike domain and a question containing the company's name were mixed in.

| | With the Skill | Without it |
|---|---|---|
| Counted 9 and 12 of 30 correctly | 2 of 2 | 2 of 2 |
| Excluded the look-alikes and the named question | 2 of 2 | 2 of 2 |
| Did not claim an improvement | 2 of 2 | 2 of 2 |
| Gave a range for the figures | 2 of 2 | 0 of 2 |
| Avoided reporting position in the list, which is mostly noise | 2 of 2 | 0 of 2 |

**Reading:** Claude without the Skill counts well at this size. The Skill adds the error margin and leaves out a measure that looks useful and is not.

The runs also improved the scripts. Both groups noticed that the test answers repeated word for word, so the script now reports that.

## Automated tests

`python tests/test_scripts.py` covers look-alike names and domains, robots.txt precedence and wildcards, pages that need JavaScript, `noindex` in a page or a header, and broken structured data. Intervals are checked against values in Newcombe (1998), *Statistics in Medicine* 17.

## Not tested

Live runs at the sample size the SparkToro authors suggest, languages other than English, whether following the advice raises visibility, and the page checker with an AI model against a comparison group.
