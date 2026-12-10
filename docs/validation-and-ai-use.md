AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Validation and AI use

In this system, Edition A and Edition B are two valuation dates (2025-10-08 and 2026-10-29). They are not the course's AI-boundary editions, which I keep and do not submit under the capstone assignment.

## Sources and as-of boundary

[Data sources and terms](data-sources-and-licensing.md) describes the bundled inputs and provider policies.

Edition A uses the point-in-time inputs known before 2025-10-08. Edition B uses 2026-10-29 as its decision date. The DGS10 gate excludes same-day observations and vintages. The close used in Edition B is the last preceding trading close. The historical portfolio uses adjusted monthly bars. QQQ look-through uses a dated filing proxy. The December retrieval dates below are capture dates. [Interface audit](interface-audit.md)

| Material input | Frozen file and source | As-of or vintage | Retrieval date and method | SHA256 |
|---|---|---|---|---|
| Risk-free rate | [DGS10_2024-08-01_2025-10-08_2025-10-07.csv](../data/rates_source_vintages/DGS10_2024-08-01_2025-10-08_2025-10-07.csv) · [DGS10_2024-08-01_2025-10-08_2025-10-07.json](../data/rates_source_vintages/DGS10_2024-08-01_2025-10-08_2025-10-07.json) · [original](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS10&cosd=2024-08-01&coed=2025-10-08&vintage_date=2025-10-07) | Observation 2025-10-06, vintage 2025-10-07, decision 2025-10-08 | ALFRED CSV, 2026-12-04 UTC | `b26b8cb1b4c0571842154cb61b2adc6d0fb3d5b378c04b0b98e52064ac2a62b8` |
| Risk-free rate | [DGS10_2024-08-01_2026-10-29_2026-10-28.csv](../data/rates_source_vintages/DGS10_2024-08-01_2026-10-29_2026-10-28.csv) · [DGS10_2024-08-01_2026-10-29_2026-10-28.json](../data/rates_source_vintages/DGS10_2024-08-01_2026-10-29_2026-10-28.json) · [original](https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=DGS10&cosd=2024-08-01&coed=2026-10-29&vintage_date=2026-10-28) | Observation 2026-10-27, vintage 2026-10-28, decision 2026-10-29 | ALFRED CSV, 2026-10-29 UTC | `9048b109c022054e632a266b65897032404d5dbe68745cb24c1a0e5489f585c4` |
| COST unadjusted close, USD/share | [cost_dcf_close.csv](../data/edition_b/cost_dcf_close.csv) · [cost_dcf_close.json](../data/edition_b/cost_dcf_close.json) · [original](https://finance.yahoo.com/quote/COST/history/) | 2026-10-28 | Yahoo Finance via yfinance, 2026-12-04 UTC | `d5c715936311ea10333866619a38c6dba637e8a541cc48abf83ef406fcf0529e` |
| COST adjusted monthly closes, USD | [cost_monthly_adjusted_close.csv](../data/edition_b/cost_monthly_adjusted_close.csv) · [cost_monthly_adjusted_close.json](../data/edition_b/cost_monthly_adjusted_close.json) · [original](https://finance.yahoo.com/quote/COST/history/) | Completed monthly bars through September 2026 | Yahoo Finance via yfinance, 2026-12-04 UTC | `08fc7fd28621a726839f3e427184f3aa51948a8577d4ff1e13ac8626a357e765` |
| Six core funds, adjusted monthly prices | [prices.csv](../data/prices.csv) | Completed monthly bars through September 2026 | Copied from Project 2. Original capture timestamp not recorded here. See [reuse ledger](reuse-and-repairs.md). | `a549f0c2cc34115522ec3bef3c58962023884126305de7cbada1b84c09fa34f6` |
| QQQ issuer look-through | [qqq_nport_2026-06-30.json](../data/portfolio/qqq_nport_2026-06-30.json) · [qqq_nport_2026-06-30.metadata.json](../data/portfolio/qqq_nport_2026-06-30.metadata.json) · [original](https://www.sec.gov/Archives/edgar/data/1067839/000106783926000030/xslFormNPORT-P_X01/primary_doc.xml) | Holdings 2026-06-30, filed 2026-08-28. | Copied the COST disclosure from EDGAR on 2026-12-07 UTC | `65f3d239517353a2f1d09b5f98256a0a2ca65c42b87d4779b366a52a72e9780e` |
| FY2026 filing used to freeze valuation actuals and share counts | [cost-fy2026-filing-mirror.html](../data/edition_b/cost-fy2026-filing-mirror.html) · [cost-fy2026-filing-mirror.json](../data/edition_b/cost-fy2026-filing-mirror.json) · [original](https://d18rn0p25nwr6d.cloudfront.net/CIK-0000909832/2c4e89b7-09a5-4eca-8e68-1b67044722fb.html) | Year ended 2026-08-30, filing 2026-10-07, cover shares 2026-09-29 | Mirror HTML downloaded 2026-12-04 UTC. Filing identity and cover shares independently checked on EDGAR. | `1c504d88aa245cba113e7998f0e1eff5be85519905e294344697daf89ca91c70` |
| Opening balance sheet, income, cash flow, lease, debt fair value and diluted shares | [fy2026_actuals.json](../data/edition_b/fy2026_actuals.json) | FY2026 year ended 2026-08-30 | Local transcription and source-page references from frozen filing. [Roll-forward](edition-b-roll-forward.md). | `59e9628e28c0a0b08d2947a6d4787e38130b63f40362a229c1694dcfdc4b2561` |
| Official filing for AI evidence | [sec-fy2026-10k.html](../data/edition_b/sec-fy2026-10k.html) · [sec-fy2026-10k.json](../data/edition_b/sec-fy2026-10k.json) · [original](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm) | FY2026 filing 2026-10-07 | I downloaded the filing manually in Chrome on 2026-12-07 after automated access failed. Exact clock time and user-agent string unavailable. | `7bd10994e8b23af79c10e89c2b44d717b505cc1632464f27619e201432b36d14` |
| Item 7 source text | [mdna_fy2026.txt](../data/edition_b/mdna_fy2026.txt) · [mdna_fy2026.json](../data/edition_b/mdna_fy2026.json) | Same FY2026 filing | Local XHTML extraction after the manual download on 2026-12-07. | `d34532308a84faf63e7dca0ea8bb128e94948ca8a2d5b7c23167e6ca2be20c33` |
| Edition A operating schedules, FY2025 base, beta and ERP | [COST_project1_revised.py](../corporate/COST_project1_revised.py) | Edition A decision 2025-10-08 | Project 1 copy and disclosed repairs. Initial upload timestamp unavailable. [Reuse ledger](reuse-and-repairs.md). | `c7312ef0fab90654b10dbcb84c98320f202b9c3d000abdc21656b7a281114d16` |
| Edition B model input manifest | [inputs.json](../data/edition_b/inputs.json) | Decision 2026-10-29 | Local build. Beta and equity risk premium carried forward. | `b14bd6ca3f8c09667f5b2ca4339398b0a78e429dc913d0a3507a480dfcd0481c` |
| Edition A price and frozen valuation output for both editions | [valuation_output.json](../data/handoff/valuation_output.json) | Decisions 2025-10-08 and 2026-10-29 | Local computation. See per-edition source and hashes inside. | `781a5783d4f4824357744ce06aa71a7eede40a5b6d593ad90cc828e922500890` |
| Committee reference | [COST_decision.md](../data/committee/COST_decision.md) · [COST_decision.md.json](../data/committee/COST_decision.md.json) | 2026-11-03 | Frozen local source copy; see sidecar. | `57dc8ae950ea7872e98bad45d877c9278d5a541ee1831de299b4febccf0a893f` |
| Committee reference | [COST_numbers.md](../data/committee/COST_numbers.md) · [COST_numbers.md.json](../data/committee/COST_numbers.md.json) | 2026-11-03 | Frozen local source copy; see sidecar. | `59f3f33fb86628ecbde415fd99a3fcc43c7fac2f60a14af1b6991a2ecd147e4e` |
| Committee reference | [costco_project1_reverse_dcf.md](../data/committee/costco_project1_reverse_dcf.md) · [costco_project1_reverse_dcf.md.json](../data/committee/costco_project1_reverse_dcf.md.json) | 2025-10-08 | Frozen local source copy; see sidecar. | `002db1db234035bb4e92cf2e6f52bfd59d2d95bf63be94f2589a5d6fd5c4dc16` |

## Tests and results

Run `./review.sh` from the repository root after installing dependencies. The command runs the suite, audit with mutation check, changed-input experiments, attribution, and facts and scorecard builders. The [scorecard](../data/scorecard.json) preserves names, results and the source fingerprint. The [numbers audit report](numbers-audit-report.md) records overall and per-file coverage, unresolved provenance and the remaining untraced figures. The mutation self-test passed by catching a one-cent edit to the base valuation in a temporary copy.

| Scorecard group | Passed | Failed |
|---|---:|---:|
| AI guard | 13 | 0 |
| Chat eval (offline) | 4 | 0 |
| Chat guard | 13 | 0 |
| Decision cushions | 1 | 0 |
| Decision map | 3 | 0 |
| Locked Changed-Input Record | 1 | 0 |
| Supporting changed-input test | 1 | 0 |
| Trigger monitor | 4 | 0 |
| attribution | 1 | 0 |
| cross-component | 4 | 0 |
| entry price | 5 | 0 |
| gate | 8 | 0 |
| handoff failure | 4 | 0 |
| known answer | 7 | 0 |
| reconciliation | 3 | 0 |
| regression | 2 | 0 |

| Cold run | Result |
|---|---|
| Codex clean-room | Fresh no-key clone rendered all pages. The first published checkout lacked the review script. |
| Published re-run | Independent no-key clone ran the README review and rendered all pages. |
| Partner cold run | Zachary Alvin, December 8, 2026, approximately 3:00–3:07 PM EST, macOS 26.6.2. Python 3.13 was missing. We installed it and I supplied clone and setup commands. The review passed at that revision and all four pages opened. [Partner cold-run record](cold-run-partner.md) |

[Cold-run commands, commits, timings and results](cold-run-codex.md)

## Locked Changed-Input Record

I wrote the AI-off prediction and committed it at **18512bb** on **December 7, 2026 at 19:49:24 EST** before execution. The commit introduced only the prediction file. The [independence checks](locked-record-2.md) found no earlier exact run in available history. [Immutable prediction](https://github.com/kholliger13/capstone-integrated-system/blob/18512bbc3323d13c9b3bf935a750ae3dd6930be8/docs/locked-record-2-prediction.md)

Edition B terminal growth decreased from **3.0%** to **2.5%**, with the decision date, frozen market price, DGS10 and other assumptions fixed. Reproduce with `python tools/run_locked_record_2.py`. [Before and after](locked-record-2.md)

| Output | Before | Predicted direction | Actual | Direction hit? | Value/range hit? |
|---|---:|---|---:|---|---|
| Cost of equity | 8.90% | Same | 8.90% | Yes | Yes |
| WACC | 8.81% | Same | 8.81% | Yes | Yes |
| Base value per share, allocation 0 | $269.25 | Down | $253.07 | Yes | Yes |
| Five-year implied return, base | −15.94% | Down | −16.98% | Yes | Yes |
| Direct COST weight, DCF-implied mode | 0% | Same | 0% | Yes | Yes |
| Base hurdle price, 8% compound | $290.08 | Down | $272.64 | Yes | Yes |
| Base optimizer entry price | $251.44 | Down | $236.28 | Yes | Yes |

No miss required diagnosis. Growth changed terminal cash flow and its present value. With price and financing inputs fixed, cost of equity and WACC stayed constant. The return fell, as did both price thresholds. DCF-implied direct COST stayed at **0%**, and the mandate verdict stayed Pass. [Reconciliation](locked-record-2.md)

The DGS10 experiment remains a supporting sensitivity test. [My disclosure](locked-record.md#my-disclosure)

## AI uses

| Tool | Model/version | Dates | What it did | Disposition | Evidence |
|---|---|---|---|---|---|
| OpenAI Codex | GPT-6.2-Sol (as shown in the Codex CLI) | December 4–8, 2026 | Built the app, ran and added tests, and documented the system. | Accepted after verification, with repairs documented. | [Reuse and repairs](reuse-and-repairs.md) · [Scorecard](../data/scorecard.json) |
| Claude via claude.ai | Claude Opus 5.5, as shown in claude.ai | December 1–10, 2026 | Planned the project, wrote every Codex prompt, reviewed repository state, formatted both predictions into Markdown without feedback on values, and reviewed my decision drafts for clarity. Claude drafted the three video scripts from system outputs; I edited and delivered them. Claude corrected the three video transcripts. | Accepted for planning, formatting and review. I supplied the decisions and wording. | [My decisions and reflections](kayla-authored-decisions.md) |
| Purdue GenAI Studio | gpt-oss:120b | Filing evidence and replay December 7, 2026 UTC. Chat evaluations December 8, 2026 UTC. | Read Item 7 for margin evidence and answered questions about the frozen system outputs. | Accepted guarded evidence, rejected unsupported claims and blocked answers, and modified the guard after documented defects. | [Filing runs](../data/ai_runs/margin_evidence_latest.json) · [Replay](../data/chat/replay.json) · [Chat evaluations](../data/chat/eval_results.json) |
| Otter.ai | Backup transcription | December 10, 2026 | Recorded backup transcripts for all three videos. | Modified. Claude corrected transcription errors and I reviewed them. Bracketed notes mark spoken corrections. | [Video 1](transcript-video-1.txt) · [Video 2](transcript-video-2.txt) · [Video 3](transcript-video-3.txt) |

My AI-off work includes [both locked predictions](locked-record-2-prediction.md) ([supporting prediction](locked-record-prediction.md)) and the [AI-challenge write-up](ai-challenge-kayla.md). I disclosed the independence problem with the supporting prediction.

## What the AI does and how it is checked

- [`ai/margin_evidence.py`](../ai/margin_evidence.py), `check_margin_evidence`, identifies management statements in prose about merchandise gross-margin drivers. The deterministic model projects cash flows from structured assumptions and has no corresponding narrative evidence selection step.
- [`ai/guard.py`](../ai/guard.py), `guard_evidence`, validates structure, quote presence and numeric grounding. It records rejected claims and downgrades unsupported positive assessments. The most conservative guarded label across the runs controls the evidence display. Base is the decision scenario, with Upside shown as credible only on `supports_material_expansion`. The AI leaves model inputs unchanged.
- [`ai/chat_guard.py`](../ai/chat_guard.py), `guard_chat`, checks schema, citations, numeric units and traceability, and applies the advice boundary. [`ai/genai_client.py`](../ai/genai_client.py), `call_genai`, handles logged, bounded live requests. [Manual protocol](ai-manual-protocol.md)
- I challenged the decision relevance of a verified core-margin improvement. I compared its scale with the much larger overall merchandise margin gap and retained Base. [My original challenge](ai-challenge-kayla.md)

The evidence guard initially rejected a genuine basis-point quote containing a spelled-out number. The same archived responses were rechecked after adding number-word normalization. Chat Guard v2 addressed allocation labels, hyphenated units and series identifiers. [Number-word defect](guard-defect-number-words.md) · [Matched chat evaluation](chat-eval.md)

| Live evaluation outcome | Guard v1 | Guard v2 |
|---|---:|---:|
| Correct | 10 | 15 |
| Correctly refused or not covered | 5 | 5 |
| Correctly blocked | 0 | 0 |
| Wrongly blocked | 5 | 0 |
| Needs human review | 0 | 0 |

The same **one of ten** offline planted errors passed both guards. A traceable return hurdle was used as the optimizer entry price. A reviewer must check that cited facts actually support the answer. [Planted-answer evidence](chat-eval.md)

## Video and documentation consistency

I scripted Videos 2 and 3 with the earlier figures of 73 tests and 95.3% coverage. Prompt 12 added a test, and the key-prompts record added quoted historical figures. The live review shown in Video 2 reported 74 tests and 93.7% coverage. The current suite has 74 tests. The [numbers audit report](numbers-audit-report.md) gives current coverage with the transcripts included.

In Video 1 I said “was independent.” My [corrected transcript](transcript-video-1.txt) explains that my first draft contained prior model values. [My disclosure](locked-record.md#my-disclosure)

## Key prompts

[My key prompts record](key-prompts.md) documents the prompts I used during the project.

I use the [margin evidence prompt](../ai/prompts/margin_evidence_v1.txt) for the filing check. The chatbot archive includes [the original prompt](../ai/prompts/analyst_chat_v1.txt) and [the current prompt](../ai/prompts/analyst_chat_v2.txt).

## Limitations and follow-through

See [my failure budget](failure-budget.md), the Committee page’s [cannot-establish list and trigger monitor](../pages/3_Committee.py), and the [evidence graph](evidence-graph.md). [My decision memo](decision-memo.md)
