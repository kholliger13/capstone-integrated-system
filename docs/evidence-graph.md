# Committee evidence graph

Edition B decision date October 29, 2026. Each row connects the displayed claim to its source, calculation, verification and analyst-owned reversal trigger. The Committee page presents the same evidence without a recommendation.

| Claim | Decision use | Component | Source/as-of | Convention/units | Calculation/output file | Test/result | Owner | Reversal trigger |
|---|---|---|---|---|---|---|---|---|
| Downside value $213.63 / $215.56 | Compare with the frozen close | Corporate | [FY2026 actuals](../data/edition_b/fy2026_actuals.json), [October 28 close](../data/edition_b/cost_dcf_close.csv), decision October 29 | Continuity DCF, USD/share, allocation 0 / 63 | [Valuation handoff](../data/handoff/valuation_output.json) | [Edition B handoff matches recomputation](../tests/test_edition_b.py) | Kayla | [Price](#price-trigger) |
| Base value $269.25 / $271.41 | Compare with the frozen close | Corporate | [FY2026 actuals](../data/edition_b/fy2026_actuals.json), [October 28 close](../data/edition_b/cost_dcf_close.csv), decision October 29 | Continuity DCF, USD/share, allocation 0 / 63 | [Valuation handoff](../data/handoff/valuation_output.json) | [Edition B handoff matches recomputation](../tests/test_edition_b.py) | Kayla | [Price](#price-trigger) |
| Upside value $308.01 / $310.27 | Examine the upside case | Corporate | [FY2026 actuals](../data/edition_b/fy2026_actuals.json), [October 28 close](../data/edition_b/cost_dcf_close.csv), decision October 29 | Continuity DCF, USD/share, allocation 0 / 63 | [Valuation handoff](../data/handoff/valuation_output.json) | [Edition B handoff matches recomputation](../tests/test_edition_b.py) | Kayla | [Margin](#margin-trigger) |
| Downside compound return −19.74% / −19.60% | Translate valuation into a portfolio input | Handoff | [Edition B valuation](../data/handoff/valuation_output.json), decision October 29 | Five-year annual compound, allocation 0 / 63 | [Implied-return function](../corporate/implied_return.py) | [Known answer, monotonicity and input validation pass](../tests/test_implied_return.py) | Kayla | [Price](#price-trigger) |
| Base compound return −15.94% / −15.81% | Supply the modeled base return | Handoff | [Edition B valuation](../data/handoff/valuation_output.json), decision October 29 | Five-year annual compound, allocation 0 / 63 | [Implied-return function](../corporate/implied_return.py) | [Known answer, monotonicity and input validation pass](../tests/test_implied_return.py) | Kayla | [Price](#price-trigger) |
| Upside compound return −13.65% / −13.52% | Check whether upside changes allocation | Handoff | [Edition B valuation](../data/handoff/valuation_output.json), decision October 29 | Five-year annual compound, allocation 0 / 63 | [Implied-return function](../corporate/implied_return.py) | [Cross-component scenario test passes](../tests/test_cross_component.py) | Kayla | [Margin](#margin-trigger) |
| Historical mode selects 5% direct COST | Compare the competing return source | Investment | [Adjusted history](../data/edition_b/cost_monthly_adjusted_close.csv), [June 30 QQQ holdings](../data/portfolio/qqq_nport_2026-06-30.json) | Annualized monthly arithmetic mean, portfolio weight | [Contradiction test](contradiction-test.md) | [Historical weight and mandate pass](../tests/test_cross_component.py) | Kayla | [Exposure](#exposure-trigger) |
| DCF-implied mode selects 0% direct COST, 0.3595% via QQQ | Compare the competing return source | Investment | [Valuation handoff](../data/handoff/valuation_output.json), [June 30 QQQ holdings](../data/portfolio/qqq_nport_2026-06-30.json) | Compound-to-arithmetic conversion, percent of portfolio | [Contradiction test](contradiction-test.md) | [DCF weight, mandate and exposure pass](../tests/test_cross_component.py) | Kayla | [Exposure](#exposure-trigger) |
| Downside hurdle $232.50 and optimizer entry $201.80 | Identify conditional thresholds | Corporate and investment | [Edition B market inputs](../data/edition_b/inputs.json), decision October 29 | USD/share, highest passing cent, full loop | [Entry calculations](entry-price.md) | [Bracket and boundary tests pass](../tests/test_entry_price.py) | Kayla | [Price](#price-trigger) |
| Base hurdle $290.08 and optimizer entry $251.44 | Distinguish the return hurdle from portfolio entry | Corporate and investment | [Edition B market inputs](../data/edition_b/inputs.json), decision October 29 | USD/share, highest passing cent, full loop | [Entry calculations](entry-price.md) | [Independent base allocator check passes](../tests/test_entry_price.py) | Kayla | [Price](#price-trigger) |
| Upside hurdle $330.11 and optimizer entry $285.95 | Check conditional threshold sensitivity | Corporate and investment | [Edition B market inputs](../data/edition_b/inputs.json), decision October 29 | USD/share, highest passing cent, full loop | [Entry calculations](entry-price.md) | [Bracket and boundary tests pass](../tests/test_entry_price.py) | Kayla | [Price](#price-trigger) |
| Required margin 18.1163% / 18.0951% | Compare market-implied operating conditions with reported margin | Corporate | [FY2026 actuals](../data/edition_b/fy2026_actuals.json), [October 28 close](../data/edition_b/cost_dcf_close.csv) | Merchandise gross margin, allocation 0 / 63 | [Edition B reverse DCF](reverse-dcf-edition-b.md) | [Both roots match price](../tests/test_reverse_dcf.py) | Kayla | [Margin](#margin-trigger) |
| Guarded AI label `does_not_support`, three of three | Apply the BASE rule and determine whether to show upside as credible | Evidence | [FY2026 Item 7](../data/edition_b/mdna_fy2026.txt), [December 7 guarded replay](../data/ai_runs/margin_evidence_latest.json) | Most conservative guarded categorical label | [Margin evidence](../ai/margin_evidence.py) | [Guard and agreement tests pass](../tests/test_ai_guard.py) | Kayla | [Margin](#margin-trigger) |
| DGS10 stress raised base value to $320.58 and retained 0% direct COST | Supporting test for allocation sensitivity to rates | Corporate and investment | [Supporting-test prediction](locked-record-prediction.md), Edition B decision October 29 | DGS10 4.99% → 3.99%, all other inputs held fixed | [Supporting changed-input test](locked-record.md) | [All outputs reproduce and mandate verdicts match](../tests/test_locked_record.py) | Kayla | [Rates](#rate-trigger) |
| Terminal-growth stress lowered base value to $253.07 and retained 0% direct COST | Verify the submitted Locked Changed-Input Record | Corporate and investment | [Locked prediction](locked-record-2-prediction.md), Edition B decision October 29 | Terminal growth 3.0% → 2.5%, other inputs frozen | [Locked Changed-Input Record](locked-record-2.md) | [Growth guards, outputs and mandate verdicts pass](../tests/test_locked_record_2.py) | Kayla | [Price](#price-trigger) |

## Candidate triggers

The full trigger table appears on [Committee](../pages/3_Committee.py) and
in the [chat fact set](../data/chat/facts.json). The following are candidates
for Kayla's selection.

### Price trigger

Compare a new close with the [base hurdle and optimizer entry](entry-price.md).

### Margin trigger

Compare new reported merchandise gross margin with the [Edition B reverse-DCF margin](reverse-dcf-edition-b.md).

### Exposure trigger

Check proposed direct plus QQQ-mediated COST exposure against the [issuer cap](interface-audit.md).

### Rate trigger

Check a DGS10 move beyond the rate threshold in the [Committee trigger table](../pages/3_Committee.py).
