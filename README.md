AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Integrated Financial Analysis System

[Reviewer’s map: how each requirement is met](docs/rubric-map.md)

This FIN 43900 capstone evaluates a Costco satellite in a six-fund core.
The corporate component values Costco and writes scenario values and
implied returns to `data/handoff/valuation_output.json`. The investment
component validates that handoff and compares DCF-implied and historical
return inputs under the same mandate. Both valuation editions use the
shared, frozen ALFRED DGS10 gate for the risk-free rate. The Committee
page assembles the evidence, conditional entry prices, limitations and
test results for analyst review.

In this system, Edition A and Edition B are two valuation dates (2025-10-08 and 2026-10-29). They are not the course's AI-boundary editions, which I keep and do not submit under the capstone assignment.

I act as the analyst for the investment committee that owns the six-fund core, applying the course-supplied exercise from my [Lab 13](https://github.com/kholliger13/project2-portfolio-app/blob/fe92024c87947d3808c0edee568fac16a8b33f54/evidence/Lab13_meridian_baselines.md) work with the six-fund rules documented in [Lab 14](https://github.com/kholliger13/project2-portfolio-app/blob/fe92024c87947d3808c0edee568fac16a8b33f54/evidence/Lab14_portfolio_app_2026_10_22.md#extension--diversified-growth-with-a-bond-floor).

## Clean-checkout setup and review

Use Git and install Python 3.13 with the [python.org macOS installer](https://www.python.org/downloads/macos/) or `brew install python@3.13`. The macOS system Python 3.9 is too old.

```sh
git clone https://github.com/kholliger13/capstone-integrated-system.git
cd capstone-integrated-system
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
./review.sh
```

The review runs the unit suite, numbers audit and mutation self-test,
locked terminal-growth experiment, supporting DGS10 test, and A-to-B attribution. It then regenerates
`data/chat/facts.json` and `data/scorecard.json`. The scorecard remains
current across a commit of the generated report when the tested code
and input fingerprint is unchanged. Use `python tools/verify_claims.py`
to list untraced citations.

## Run the app

```sh
python -m streamlit run app.py
```

- **Valuation** compares the Edition A and B scenarios, prices, source dates and implied returns.
- **Portfolio** compares the capped COST allocations under Historical and DCF-implied modes and reports mandate checks.
- **Committee** shows the price thresholds, reverse DCF, Decision Map, trigger monitor, guarded filing evidence and trust scorecard.
- **Ask the analyst** replays guarded questions and answers, or accepts live questions about the system's output when a key is available.

## AI component

- `ai/margin_evidence.py` and `check_margin_evidence` run the filing evidence check and combine the guarded assessments.
- `ai/guard.py` and `guard_evidence` verify the filing quotes and numbers.
- `ai/chat_guard.py` and `guard_chat` validate chat citations, numeric provenance and units, and applies the advice boundary.
- `ai/genai_client.py` and `call_genai` send live requests to Purdue GenAI Studio.

The key is optional. With no key, both AI features use frozen replay.
Set `GENAI_API_KEY` in the environment or the ignored local `.env` for
live calls. The review and tests use frozen inputs and mocked network
responses.

## Evidence and review files

- [Data sources and terms](docs/data-sources-and-licensing.md) — bundled inputs, provider terms, and the price refresh tool.

- [My AI challenge](docs/ai-challenge-kayla.md) — my challenge to the margin evidence.
- [AI manual protocol](docs/ai-manual-protocol.md) — exact prompt and offline guard workflow.
- [Chat evaluation](docs/chat-eval.md) — live evaluation, planted failures and preserved guard defects.
- [Chat replay review](docs/chat-replay-review.md) — live replay outcomes and guard limitations.
- [Partner cold run](docs/cold-run-partner.md) — first failure and successful reproduction.
- [Clean-room run](docs/cold-run-codex.md) — independent GitHub checkout and first failure.
- [Cross-component contradiction](docs/contradiction-test.md) — historical versus DCF-implied outcomes across editions.
- [Driver attribution](docs/driver-attribution-a-to-b.md) — A-to-B Shapley decomposition and all orderings.
- [Forecast accuracy](docs/edition-a-vs-fy2026-actuals.md) — Edition A forecast versus FY2026 reported results.
- [Edition B roll-forward](docs/edition-b-roll-forward.md) — filing inputs, forecast years and stub method.
- [Entry-price diagnostics](docs/entry-price.md) — separate return hurdle and optimizer entry calculations.
- [Evidence graph](docs/evidence-graph.md) — committee claims, source files, tests and triggers.
- [Failure-budget candidates](docs/failure-budget-candidates.md) — unranked candidates for analyst selection.
- [Numbers audit report](docs/numbers-audit-report.md) — financial coverage by file and remaining untraced citations.
- [Number-word guard defect](docs/guard-defect-number-words.md) — original rejection and offline recheck.
- [Interface audit](docs/interface-audit.md) — data, unit, timing and handoff contracts.
- [My locked prediction](docs/locked-record-2-prediction.md) — sealed AI-off terminal-growth prediction.
- [Locked Changed-Input Record](docs/locked-record-2.md) — submitted terminal-growth test and prediction comparison.
- [My supporting DGS10 prediction](docs/locked-record-prediction.md) — my rate-stress prediction.
- [Supporting changed-input test](docs/locked-record.md) — DGS10 stress and prediction comparison.
- [Locked capex rerun](docs/repair1-locked-capex-rerun.md) — rerun at the final Project 1 WACC.
- [Reuse and repairs](docs/reuse-and-repairs.md) — provenance of reused material and repairs.
- [Edition B reverse DCF](docs/reverse-dcf-edition-b.md) — gross-margin roots at the frozen share price.

- [Analyst decisions and reflections](docs/kayla-authored-decisions.md) — my original committee decisions and reflections.
- [Decision cushions](docs/decision-cushions.md) — fixed-mix return stress and COST price distances.
- [Decision memo](docs/decision-memo.md) — committee ask, recommendation, decision evidence and system verdict.
- [Final failure budget](docs/failure-budget.md) — the risks and responses I selected.
- [Launch-post draft](docs/launch-post.md) — public-facing account of the capstone and its validation.
- [Submission manifest](docs/submission-manifest.md) — artifact locations, video evidence, and access checks.
- [Key prompts](docs/key-prompts.md) — my prompt record, with [versioned system prompts](docs/validation-and-ai-use.md#key-prompts).
- [Validation and AI use](docs/validation-and-ai-use.md) — sources, tests, locked records and AI disclosures.

- [Visible executed output](docs/visible-output.md) — browser captures of the frozen results and guarded replay.

## Recommendation

**In my own words**

I ask the committee to vote to keep direct COST at 0% for this decision and adopt these conditions for reconsideration.

[Decision memo](docs/decision-memo.md) · [Committee page](pages/3_Committee.py)

## Videos

- [FIN 43900 Capstone — Video 1: How I built it with AI](https://youtu.be/pvuti7ScGWo) · [Corrected transcript](docs/transcript-video-1.txt)
- [FIN 43900 Capstone — Video 2: Technical Overview](https://youtu.be/1i_i_fRuS_Y) · [Corrected transcript](docs/transcript-video-2.txt)
- [FIN 43900 Capstone — Video 3: Committee presentation](https://youtu.be/5YcVSLMZ4Hw) · [Corrected transcript](docs/transcript-video-3.txt)

## My system verdict

I would approve the system as decision support, with the committee retaining responsibility for any trade. The tests, numbers audit, and published and partner cold runs show that the calculations reproduce, but the chatbot guard missed 1 of 10 planted errors: a number can be traceable and still be used in the wrong context. Before any trade, the analyst should use the trigger monitor to refresh the price and QQQ exposure, review beta, the equity risk premium, terminal growth, and the margin, sales growth, and capex assumptions, and verify that any chatbot answer used in the decision applies its cited facts correctly.
