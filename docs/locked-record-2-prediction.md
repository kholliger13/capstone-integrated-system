# Locked Changed-Input Record 2 — AI-off prediction

Written by Kayla Holliger without AI on 2026-12-07, 7:49 PM EST. No model was run for this input before this commit. I pasted it into Claude only to save it to a file; Claude gave no feedback on the values.

Changed input: terminal growth, Edition B (decision date 2026-10-29), 3.0% → 2.5%. Everything else unchanged.

| Output | Current value | Predicted direction | Estimated new value or range | Why |
|---|---:|:---:|---:|---|
| Cost of equity | 8.90% | Same | 8.90% | Terminal growth doesn’t enter the cost-of-equity calculation. |
| WACC | 8.81% | Same | 8.81% at the frozen close | The market price, financing weights, and component costs stay fixed at the frozen close. |
| Base value per share, allocation 0 | $269.25 | Down | $250–$255 | Lower terminal growth reduces the first terminal-year cash flow and widens the gap between WACC and growth. Both effects lower terminal value. |
| Five-year implied return, base | −15.94% | Down | About −17.2% to −16.8% | Lower intrinsic value worsens the implied return at the same share price and cost of equity. |
| Direct COST weight, DCF-implied mode | 0% | Same | 0% | The DCF-implied return was already too low for the optimizer to select COST at the frozen close. I expect this change to lower it further. |
| Base hurdle price, 8% compound | $290.08 | Down | $265–$278 | A lower valuation should reduce the highest price that still clears the return hurdle. WACC can still vary with the trial price in the solver. |
| Base optimizer entry price | $251.44 | Down | $230–$242 | I expect the optimizer to require a lower share price before the DCF-implied return supports a 5% direct allocation under the same constraints. |

**Does the decision change?**
I expect the DCF-implied portfolio to stay at 0% direct COST. The frozen $982.73 close is already above both thresholds, and I expect both to fall.

**What would surprise me?**
A 5% direct COST allocation at the frozen close would surprise me because the change should lower the return sent to the optimizer. I’d check whether the run used the stressed DCF return, the frozen price, and the same portfolio constraints. A change in WACC at the frozen close would also surprise me and would prompt me to check whether another input changed.
