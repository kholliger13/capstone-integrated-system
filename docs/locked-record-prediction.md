# Locked Changed-Input Record — AI-off prediction

Written by Kayla Holliger without AI on 2026-12-07, 12:32 PM EST. I pasted this into Claude only to fix the Markdown layout; Claude gave no feedback on the values.

Changed input: DGS10 risk-free rate, Edition B (decision date 2026-10-29), 4.99% → 3.99%. Everything else unchanged.

| Output | Current value | Predicted direction | Estimated new value or range | Why |
|---|---:|:---:|---:|---|
| Cost of equity | 8.90% | Down | About 7.9% | With beta and the equity risk premium fixed, the 1 percentage point drop in the risk-free rate passes through directly. |
| WACC | 8.81% | Down | About 7.8% | Equity accounts for most of the capital structure, so most of the decrease passes through to WACC. |
| Base value per share (alloc 0) | $269.25 | Up | $310–$330 | A lower WACC raises the present value of forecast cash flows and terminal value. |
| 5-yr implied return, base | −15.94% | Up | About −14.5% to −13% | Higher intrinsic value improves the implied return. The lower cost of equity partly offsets that gain by slowing assumed growth in intrinsic value. |
| COST weight, DCF-implied mode | 0% | Same | 0% | At the frozen share price, the implied return is likely still too low for the optimizer to select COST. |
| Base hurdle price (8%) | $290.08 | Up | $315–$340 | A higher intrinsic value should let investors pay more and still meet the 8% return hurdle. |
| Base optimizer entry price | $251.44 | Up | $270–$295 | The improved implied return should let COST qualify for a 5% direct allocation at a higher price under the same portfolio constraints. |

**Does the committee decision change?**
No, I expect the committee to keep COST at 0%. The frozen $982.73 close is well above both estimated entry thresholds.

**What would surprise me, and what would it mean?**
A 5% direct COST allocation at the frozen close would surprise me. It would mean either the optimizer is more sensitive to the rate change than I expect or it used a different return, price, or constraint.
