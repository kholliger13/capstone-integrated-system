AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Locked Changed-Input Record 2

## Independence checks

- **Prediction commit.** [Kayla’s AI-off prediction at commit 18512bb](https://github.com/kholliger13/capstone-integrated-system/blob/18512bbc3323d13c9b3bf935a750ae3dd6930be8/docs/locked-record-2-prediction.md) is timestamped December 7, 2026, 19:49:24 EST. `git diff-tree --no-commit-id --name-status -r 18512bb` returned only `A docs/locked-record-2-prediction.md`.
- **Pre-run code and data.** HEAD was `18512bb`. `git diff --stat 18512bb HEAD -- corporate/ investment/ data/ tools/` returned no output. These checks were recorded before implementing or running the experiment.
- **Earlier-run search.** The pre-run search covered all 42 commits reachable from repository refs and 179 unique tracked file versions, including AI runs, chat records and docs. It searched full file contents for terminal growth near `2.5%`, `2.50%`, `0.025` and `.025`, including across line breaks. The only contextual match was the prediction itself. A broader history search also found the earlier 2.5% of sales **capex** stress in commit `3336f0b`. **Exact earlier Edition B run at 2.5% terminal growth: none found.** The check covers repository evidence available before the run.

## Changed-input result

[Prediction file](locked-record-2-prediction.md). Edition B as of
October 29, 2026, base scenario, USD 0 million lease-interest allocation,
five-year horizon. Terminal growth changed from **3.0% to 2.5%**, a
decrease of 0.50 percentage point. Frozen DGS10 remained **4.99%**
and the frozen close remained **$982.73**. Reproduce with
`python tools/run_locked_record_2.py`. The experimental handoff is temporary.

| Output | Before | Predicted (verbatim) | Actual | Direction hit? | Value/range hit? |
|---|---:|---|---:|---|---|
| Cost of equity | 8.90% | Same · 8.90% | 8.90% | Yes | Yes |
| WACC | 8.81% | Same · 8.81% at the frozen close | 8.81% | Yes | Yes |
| Base value per share, allocation 0 | $269.25 | Down · $250–$255 | $253.07 | Yes | Yes |
| Five-year implied return, base | −15.94% | Down · About −17.2% to −16.8% | −16.98% | Yes | Yes |
| Direct COST weight, DCF-implied mode | 0% | Same · 0% | 0% | Yes | Yes |
| Base hurdle price, 8% compound | $290.08 | Down · $265–$278 | $272.64 | Yes | Yes |
| Base optimizer entry price | $251.44 | Down · $230–$242 | $236.28 | Yes | Yes |

All seven directions and values or ranges matched. At the frozen close,
WACC remained 8.812082%. The continuity-implied terminal ROIC fell from
7.9684% to 6.6403%, and the DCF's terminal ROIC input remained 20%.
Both ROIC measures and WACC exceeded terminal growth in both cases.
Terminal FCFF fell from $7,514.47 million to $7,477.99 million while the
WACC-minus-growth spread widened from 5.812082 to 6.312082 percentage
points. The present value of the explicit forecast stayed fixed.

**Decision effect.** The DCF-implied mix retained 0% direct COST,
8.3063% annual portfolio return, and 11.4256% annual volatility. Its
mandate verdict remained Pass. No modeled mandate verdict changed.

## What I learned (Kayla)

**Written by Kayla Holliger**

All my predictions matched the results: cutting terminal growth from 3.0% to 2.5% lowered base value by about $16 to $253.07, the return hurdle to $272.64, and the optimizer entry price to $236.28. The unchanged cost of equity and WACC at the frozen close confirmed that I had correctly separated the discount-rate inputs from the assumption driving terminal cash flow. A half-point cut to an assumption that matters this much moved the valuation, but direct COST stayed at 0%. The $982.73 frozen close was still far above both thresholds, so the change did not come close to reversing the allocation.
