# Repair 1 — locked capex rerun

The original locked test raised cash capex from 2.0% to 2.5% of sales in each forecast year. This rerun uses the current continuity model, the same locked input configurations, zero finance-lease interest allocation, and the October 8, 2025 valuation date. It uses Project 1's final as-built WACC from capstone commit `109b532`. The original record comes from `/Users/kaylaholliger/Documents/Courses/AIFinance2026/KaylaHolliger/locked_capex_test_2026_10_19/actual_results.json` (locked pre-run commit `9d792566c6ef2db20db7e375e636888509047595`).

| Metric | Original locked run | Current model at final Project 1 WACC |
|---|---:|---:|
| WACC | 7.732851% | 7.963039% |
| Base (USD/share) | $280.29 | $267.53 |
| Stressed (USD/share) | $203.50 | $194.31 |
| Decrease | 27.40% | 27.37% |

The stress lowered value in both runs. Base and stressed values stayed below the original benchmark price of $914.80 per share, so the original watch/defer implication held. In every forecast year the full-year FCFF decline equaled incremental capex, while NOPAT and D&A matched. Restoring the base input reproduced the rerun baseline exactly.
