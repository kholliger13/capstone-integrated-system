# Costco entry-price diagnostics

Edition B as of 2026-10-29. Frozen unadjusted close $982.73 per share on 2026-10-28. All scenarios use zero finance-lease interest allocation, the five-year convergence horizon and the full 59 monthly return window unless indicated.

The full calculation replaces the trial share price in the WACC equity weight, revalues the continuity DCF, computes the compound annual return, and applies the historical variance adjustment before evaluating the optimizer. Other Edition B inputs stay fixed. The simplified version holds WACC constant at the market-price Edition B WACC. The hurdle applies 8% to the compound rate. The optimizer applies the 8% portfolio objective to arithmetic returns and enforces the reserve floor and COST issuer cap.

The entry replay precomputes portfolio volatility, reserve weight, issuer exposure, and core return for the same integer grid. For each trial, it selects the lowest-volatility feasible mix using the original grid order as tie break. Trial returns are used only in this diagnostic. The Portfolio page continues to read valuation results from the frozen JSON.

Each scan checked 188 prices from $50.00 to $982.73 in $5.00 steps plus the final quote. Bisection isolates the highest passing cent and the next failing cent. The hurdle root is also refined inside that interval for the equality test. The thresholds are conditional model outputs.

| Scenario | Full hurdle | Fixed-WACC hurdle | Difference | Full optimizer entry | Fixed-WACC optimizer entry | Difference |
|---|---:|---:|---:|---:|---:|---:|
| Downside | $232.50 | $222.68 | $+9.82 | $201.80 | $191.67 | $+10.13 |
| Base | $290.08 | $280.66 | $+9.42 | $251.44 | $241.58 | $+9.86 |
| Upside | $330.11 | $321.07 | $+9.04 | $285.95 | $276.36 | $+9.59 |

## Scan and boundary checks

| Scenario | WACC method | Hurdle scan bracket | Optimizer scan bracket | Hurdle root (USD/share) | Compound at first failing cent | Optimizer direct COST at passing → failing cent |
|---|---|---:|---:|---:|---:|---:|
| Downside | full | $230.00–$235.00 | $200.00–$205.00 | 232.50513885 | 7.9995235% | 5% → 0% |
| Downside | fixed | $220.00–$225.00 | $190.00–$195.00 | 222.68954765 | 7.9999561% | 5% → 0% |
| Base | full | $290.00–$295.00 | $250.00–$255.00 | 290.08405050 | 7.9995366% | 5% → 0% |
| Base | fixed | $280.00–$285.00 | $240.00–$245.00 | 280.66624061 | 7.9997107% | 5% → 0% |
| Upside | full | $330.00–$335.00 | $285.00–$290.00 | 330.11642729 | 7.9997566% | 5% → 0% |
| Upside | fixed | $320.00–$325.00 | $275.00–$280.00 | 321.07507436 | 7.9996686% | 5% → 0% |

The scanned compound return declined and direct COST weight was non-increasing in every scenario under both WACC methods. All six sensitivity scans were also bracketed and monotone. These checks apply to the observed scan grid.

## Base-case hurdle sensitivity

| Horizon | Full-loop hurdle (USD/share) |
|---:|---:|
| 3 years | $285.51 |
| 5 years | $290.08 |
| 10 years | $301.84 |

| Fixed WACC case | WACC | Five-year hurdle (USD/share) |
|---|---:|---:|
| −1 pp | 7.812082% | $335.23 |
| Edition B | 8.812082% | $280.66 |
| +1 pp | 9.812082% | $242.13 |

[Edition B inputs](../data/edition_b/inputs.json) · [Portfolio interface](interface-audit.md) · [Entry solver](../corporate/entry_price.py)
