AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Costco satellite | Committee decision memo

## Decision frame

| Item | Scope |
|---|---|
| Intended user | Investment committee for the six-fund core |
| Action | Whether to add a direct COST satellite, with total COST exposure capped at 5% including QQQ look-through |
| Horizon | 5-year implied return, decision date 2026-10-29 |
| Mandate source | Course-supplied [Lab 13](https://github.com/kholliger13/project2-portfolio-app/blob/fe92024c87947d3808c0edee568fac16a8b33f54/evidence/Lab13_meridian_baselines.md) exercise, adapted to six funds in [Lab 14](https://github.com/kholliger13/project2-portfolio-app/blob/fe92024c87947d3808c0edee568fac16a8b33f54/evidence/Lab14_portfolio_app_2026_10_22.md#extension--diversified-growth-with-a-bond-floor) |
| Constraints | 8% return objective, ≥20% in LQD + TLT, 5% issuer cap, 5-point weight grid |
| Valuation editions | Edition A is 2025-10-08 point-in-time. Edition B is 2026-10-29 after the FY2026 10-K (see note below). |
| Committee ask | [See my committee ask below](#committee-ask) |

In this system, Edition A and Edition B are two valuation dates (2025-10-08 and 2026-10-29). They are not the course's AI-boundary editions, which I keep and do not submit under the capstone assignment.

## Committee ask

**In my own words**

I ask the committee to vote to keep direct COST at 0% for this decision and adopt these conditions for reconsideration.

## Recommendation

**In my own words**

I recommend 0% direct COST at the frozen $982.73 close. I give more weight to the DCF-implied return because it explicitly starts from the price the committee would pay and ties the forward return to projected cash flows. The historical return is a useful comparison, but the gains earned in that sample do not tell me what return to expect from this starting price. I would review the case near the $290.08 return hurdle and reconsider adding COST at or below the $251.44 base optimizer entry price, subject to a fresh run. With QQQ at 20%, the modeled 0.36% indirect exposure leaves about 4.64% of headroom for direct COST. On the current 5-point grid, a full 5% direct position would require removing QQQ from the mix. The system cannot establish whether the carried-over beta, equity risk premium, or operating assumptions still hold. I would review the case quarterly and rerun it sooner if a new 10-K puts merchandise gross margin near 18.1%, DGS10 moves by more than one percentage point, or refreshed holdings show that proposed total COST exposure would exceed 5%. I ask the committee to vote to keep direct COST at 0% for this decision and adopt these conditions for reconsideration.

## Evidence

Edition B decision date **2026-10-29**, base financing convention with zero lease-interest allocation. The **$982.73** unadjusted close is from **2026-10-28**. [Valuation handoff](../data/handoff/valuation_output.json)

| Scenario | Intrinsic value (USD/share) | Five-year implied compound return |
|---|---:|---:|
| Downside | $213.63 | −19.74% |
| Base | $269.25 | −15.94% |
| Upside | $308.01 | −13.65% |

- **Merchandise gross margin.** Reverse DCF: **18.1163%** required versus **11.0911%** reported for FY2026. [Reverse DCF](reverse-dcf-edition-b.md)
- **Portfolio contradiction.** Historical selects **5%** direct COST at **11.4197%** annual volatility. DCF-implied selects **0%** at **11.4256%**, about **0.006 pp** higher. Both pass. [Cross-component test](contradiction-test.md)
- **Base thresholds.** Compound return hurdle **$290.08**. Optimizer entry price **$251.44**. [Entry-price diagnostics](entry-price.md)
- **Decision Map.** Only **19%** margin with **3.5%** terminal growth selects COST at the frozen close. [Frozen map](../data/decision_map.json)
- **Return cushion.** A uniform cut beyond **0.3063 pp** (rounded) takes my fixed DCF-implied mix below the objective. [Decision cushions](decision-cushions.md)
- **Filing evidence.** All three guarded runs returned `does_not_support`. The rule retained Base. [Guarded runs](../data/ai_runs/margin_evidence_latest.json) · [My challenge](ai-challenge-kayla.md)

## Reversal triggers and review cadence

**Excerpts in my own words**

- “I would review the case near the $290.08 return hurdle and reconsider adding COST at or below the $251.44 base optimizer entry price, subject to a fresh run.”
- “I would review the case quarterly and rerun it sooner if a new 10-K puts merchandise gross margin near 18.1%, DGS10 moves by more than one percentage point, or refreshed holdings show that proposed total COST exposure would exceed 5%.”

[Trigger monitor on the Committee page](../pages/3_Committee.py)

## What the system cannot establish

Beta, the equity risk premium, and operating assumptions were carried forward. The historical portfolio sample gives no forward assurance, and the QQQ disclosure predates the decision-date holdings it proxies. The filing guard establishes that evidence is in the source. Interpreting its financial importance requires analyst judgment. [Committee limitations](../pages/3_Committee.py) · [Failure budget](failure-budget.md)

## System verdict

**In my own words**

I would approve the system as decision support, with the committee retaining responsibility for any trade. The tests, numbers audit, and published and partner cold runs show that the calculations reproduce, but the chatbot guard missed 1 of 10 planted errors: a number can be traceable and still be used in the wrong context. Before any trade, the analyst should use the trigger monitor to refresh the price and QQQ exposure, review beta, the equity risk premium, terminal growth, and the margin, sales growth, and capex assumptions, and verify that any chatbot answer used in the decision applies its cited facts correctly.

## Locked Changed-Input Record

In Edition B, reducing terminal growth from **3.0%** to **2.5%** lowered base value to **$253.07**. Direct COST stayed at **0%**, and the mandate verdict stayed Pass. [Submitted Record 2](locked-record-2.md)

The DGS10 experiment is a [supporting test with my disclosure](locked-record.md).
