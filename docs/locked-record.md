AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Edition B locked changed-input result

**Status: supporting changed-input test, not the submitted Locked Changed-Input Record. See [docs/locked-record-2.md](locked-record-2.md).**

## Disclosure (Kayla)

**In my own words**

My first DGS10 prediction was not independent because my draft included values from a prior model run. I kept the original record intact and treat it as a supporting sensitivity test. For Record 2, I chose a terminal-growth change I had never run, committed my prediction before running it, and checked the repository history for an earlier run of the same change. The history search found none.

## Supporting DGS10 stress result


Kayla's [AI-off prediction](locked-record-prediction.md) was present in
[commit 3deb079](https://github.com/kholliger13/capstone-integrated-system/blob/3deb079/docs/locked-record-prediction.md),
timestamped December 7, 2026 at 12:32:25 EST. Before implementing the
experiment, HEAD was `35a1262`. Running
`git diff --stat 3deb079 35a1262 -- corporate/ investment/ data/`
returned no output. The predicted inputs and the pre-run app code and
data therefore came from the same revision of those directories.

Edition B decision date October 29, 2026. The only input override is
DGS10 from **4.99% to 3.99%**, a decrease of 1.00 percentage point.
The calculation uses the base scenario, USD 0 million allocation, and
five-year horizon. The frozen market quote stays $982.73. The experimental
handoff is temporary. Run `python tools/run_locked_record.py`.

| Output | Before | Predicted (verbatim) | Actual | Direction hit? | Value/range hit? |
|---|---:|---|---:|---|---|
| Cost of equity | 8.90% | Down · About 7.9% | 7.90% | Yes | Yes |
| WACC | 8.81% | Down · About 7.8% | 7.83% | Yes | Yes |
| Base value per share (alloc 0) | $269.25 | Up · $310–$330 | $320.58 | Yes | Yes |
| 5-yr implied return, base | −15.94% | Up · About −14.5% to −13% | −13.76% | Yes | Yes |
| COST weight, DCF-implied mode | 0% | Same · 0% | 0% | Yes | Yes |
| Base hurdle price (8%) | $290.08 | Up · $315–$340 | $328.04 | Yes | Yes |
| Base optimizer entry price | $251.44 | Up · $270–$295 | $284.13 | Yes | Yes |

“About” predictions match at the stated one-decimal precision. All
listed directions and values or ranges matched. COST's arithmetic annual
return input moved from −13.25% to −11.06%. The constrained DCF-implied
mix retained 0% direct COST, 8.3063% annual portfolio return and 11.4256%
annual volatility. No mandate verdict changed for the constrained mixes,
six-fund core or either baseline.

## What I learned (Kayla)

Not applicable: Record 1 is a supporting test; my reflection is in [locked-record-2.md](locked-record-2.md).
