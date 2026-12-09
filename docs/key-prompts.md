# Key prompts — what I asked AI, what it produced, and how I verified it

AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

The course syllabus asks for an AI-use record with the key prompts, what the AI produced, and how I verified it. This file holds the prompts. Claude wrote each Codex prompt at my request in one claude.ai conversation (Dec 1–9, 2026); I pasted each one into the Codex CLI (GPT-6.2-Sol) in VS Code, read Codex's final report, and pushed the result with GitHub Desktop. Claude drafted this file from that conversation, and I reviewed it before committing.

The prompts that run inside the system are versioned in the repository: [margin evidence v1](../ai/prompts/margin_evidence_v1.txt), [analyst chat v1](../ai/prompts/analyst_chat_v1.txt) and [analyst chat v2](../ai/prompts/analyst_chat_v2.txt).

## Summary

| Prompt | What I asked for | What Codex produced | How it was verified |
|---|---|---|---|
| 1 | Scaffold the repo, reuse Project 1 and 2 with disclosure, wire DGS10 into WACC, Edition A known answer | Repo, reuse log, point-in-time rate gate; it stopped at a mismatch (4.13% vs 4.18%) | Codex stopped instead of tuning; I approved treating it as Repair #3; Claude re-ran the tests on a fresh clone |
| 2 | Edition B inputs, Project 1 repairs, implied return, handoff JSON | Frozen Edition B inputs; it stopped to ask before rolling the base year to FY2026 | I approved the roll-forward with assumptions held fixed; Claude independently recomputed the implied returns |
| 3 | COST satellite, QQQ look-through, return toggle, contradiction and handoff-failure tests | Page 2, unit conversion, interface audit | Project 2 regression reproduced; Claude checked the conversion and look-through arithmetic |
| 4 | Entry-price solver, committee page, trust scorecard | Hurdle and entry prices with full WACC loop | Bracket and monotonicity checks; Claude caught a stale-scorecard design flaw, fixed in Prompt 5 |
| 5 | Fixes, Edition B reverse DCF, the load-bearing AI component with guard | Live GenAI runs; guard rejected a true quote ("three basis points") | I challenged a passing claim myself ([my challenge](ai-challenge-kayla.md)); guard defect fixed in Prompt 6 |
| 6, 6b | Guard fixes, 3-run consistency, chatbot with number guard | Chat replay; one misleading answer passed, one false block | Before/after records kept; fixes tested |
| 7 | Run Locked Record 1, attribution, numbers audit, review.sh, cold run, README | Record 1 matched exactly | Claude flagged that my first draft contained values from a model run; I reclassified Record 1 and made Record 2 |
| 8 | Run Locked Record 2 with independence checks | No earlier 2.5% run in history; all predictions in range | Commit 18512bb precedes the run |
| 9, 9b | Audit coverage, Decision Map, trigger monitor, chatbot evaluation, guard v2 | 95% coverage; 15/20 chatbot answers correct | Offline planted answers 9/10 caught; monitor default reproduces frozen prices |
| 10 | Final documents with my words copied verbatim | Memo, validation record, launch post, manifest | Codex diff-checked my text; Claude read the memo and validation record |
| 11 | Visible output screenshots, decision frame, Edition note | Seven screenshots, decision frame | review.sh passed; partner cold run passed |
| 12 | Project 2 feedback fixes (voice, mandate source, data terms, cushions) | See commit history | review.sh |

## Prompt 1 — scaffold, reuse and the shared risk-free input

```
I am building my FIN 43900 capstone: an Integrated Financial Analysis System. Work carefully and stop at the end of this step; do not start later steps.

CONTEXT
- Course folder: /Users/kaylaholliger/Documents/Courses/AIFinance2026/KaylaHolliger. Confirm this full path before creating or editing anything (see AGENTS.md there).
- Project 1 (corporate): Costco DCF. Current model = COST_project1_revised.py in that folder (WACC 7.963039%, base continuity value $267.53/share at 0 lease-interest allocation, valuation date Oct 8, 2025, price $914.80). frozen_costco_model.py is the locked capex-test version; do not modify it.
- Project 2 (investment): my local clone of github.com/kholliger13/project2-portfolio-app (find it on this Mac; frozen at commit fe92024). Do NOT modify that repo.
- Capstone question: should the committee add a Costco satellite position (max 5%) to the six-fund core (QQQ, XLE, EWZ, LQD, TLT, FBMPX), and should the committee approve, revise, defer or reject this system for decision use?

TASK 1 — Use my existing repo (do NOT create a new one or run git init)
- I already created an empty GitHub repo named capstone-integrated-system with GitHub Desktop. Find its local folder on this Mac. Print the path and its git remote URL, and confirm the remote is github.com/kholliger13/capstone-integrated-system before changing anything. If you find more than one candidate or none, STOP and ask me.
- Python 3.13 venv, requirements.txt pinned. .gitignore must exclude .venv, __pycache__, .env. Add .env.example with GENAI_API_KEY= (empty).
- Structure: app.py (Streamlit multipage entry), pages/, corporate/, investment/, data/, docs/, tests/.

TASK 2 — Reuse with disclosure: copy (do not move) the Project 1 model and the Project 2 engine files; write docs/reuse-and-repairs.md with original path, commit hash, SHA256 and what changed; list the two known Project 1 issues as OPEN.

TASK 3 — Wire the shared input: replace the hardcoded risk_free=.0413 with a function that returns DGS10 from the captured FRED/ALFRED vintage using Project 2's point-in-time rule (only data published before the decision date). Fail loudly on any out-of-range, missing or post-decision vintage.

TASK 4 — Edition A known answer: tests must reproduce risk-free 4.13%, WACC 7.963039% and base value $267.53. If anything does not match, STOP and report the gap — do not tune inputs to force a match.

TASK 5 — Valuation page (first version) with source/as-of lines and the AI-use and education statements.

TASK 6 — README (minimal).

RULES: Never invent or estimate a financial number. No API keys in code or commits. Small commits.
```

Follow-up after Codex stopped at the 4.13% vs 4.18% mismatch:

```
Good stop. This is a real finding, not a mismatch to tune away. Freeze the exact ALFRED DGS10 vintage you downloaded with a JSON sidecar. Write two test groups: "as_built" (risk-free overridden to 0.0413 reproduces Project 1 exactly) and "point_in_time" (decision date 2025-10-08 gives 4.18%, WACC 8.012208%, base $264.95–$267.45), plus gate tests. Record Repair #3 (FIXED) with a before/after table, then finish Prompt 1.
```

## Prompt 2 — Edition B, repairs and the implied-return handoff

```
GOAL: Edition B = the Costco valuation as of decision date 2026-10-29, plus the two open Project 1 repairs, plus the implied-return output that Page 2 will consume.

TASK 1 — Edition B inputs, frozen with provenance: DGS10 through the point-in-time gate; COST unadjusted close before 2026-10-29 and adjusted monthly closes aligned with prices.csv; shares outstanding and filing date from the FY2026 10-K (STOP if filed after the decision date); beta and ERP carried over and labeled.
TASK 2 — Repair #2: net income mismatch — explain, fix, and test.
TASK 3 — Repair #1: re-run the locked capex change at the final WACC without editing the original record.
TASK 4 — Roll-forward assessment: assess first; STOP for my approval before rolling the base year.
TASK 5 — implied_annual_return(value, price, cost_of_equity, horizon) = (1 + ke) × (value / price)^(1/horizon) − 1, validated; write data/handoff/valuation_output.json as the ONLY interface to the portfolio side.
TASK 6 — Valuation page with an edition toggle and an A→B change table.

RULES: never invent a number; every value traces to a frozen file. Raise errors instead of defaulting.
```

My approval of the roll-forward:

```
Approved, with these conditions: roll the base year to FY2026 actuals, each input sourced to a 10-K page with a frozen copy (STOP if anything is missing). Do NOT change operating assumptions — apply Edition A's exact driver schedules to FY2027–FY2031. Keep Edition A runnable. Add a forecast-accuracy table of Edition A's FY2026 forecast vs FY2026 actuals. Add tests that the Edition B balance sheet balances, net income reconciles, and no FY2026 cash flow is discounted.
```

## Prompt 3 — portfolio integration

```
GOAL: Page 2. Add Costco as a capped satellite to the Project 2 six-fund core, receive its return estimate ONLY from valuation_output.json, and show the contradiction between a historical and a DCF-implied return.

TASK 1 — Regression first: the engine must reproduce Project 2 (QQQ 20, XLE 25, LQD 55; 8.31%; 11.43%; 53,130 mixes). STOP if not.
TASK 2 — COST satellite: direct weight {0%, 5%}; total COST exposure = direct + (COST % of QQQ) × QQQ weight ≤ 5%; use QQQ holdings published before the decision date or label the as-of violation.
TASK 3 — Return source toggle; validate the handoff JSON on load; convert compound to arithmetic (arithmetic ≈ compound + 0.5σ²) and record the convention.
TASK 4 — Contradiction test across both editions and all scenarios; a visible "Components disagree" warning; no auto-pick.
TASK 5 — Shared-input failure tests (price date after decision date, hash mismatch, missing field, non-finite return).
TASK 6 — docs/interface-audit.md.
TASK 7 — Page 2 layout.
```

## Prompt 4 — entry prices, committee page, scorecard

```
GOAL: Page 3. Compute the Costco buy-below price, show a self-grading trust scorecard, and lay out the decision evidence. Do NOT write the recommendation.

TASK 1 — Full loop: candidate price → WACC → DCF value → implied return → arithmetic conversion → optimizer COST weight. Solve the hurdle price (implied compound return ≥ 8%) and the optimizer entry price (optimizer selects 5%) per scenario; scan then bisect to $0.01; report non-monotonic behavior instead of forcing a result; also report the fixed-WACC version.
TASK 2 — tools/build_scorecard.py and a stale check.
TASK 3 — Committee page sections, with recommendation and verdict left as placeholders for me.
TASK 4 — All tests pass.
```

## Prompt 5 — the load-bearing AI component

```
PART A — Fix the scorecard staleness check (fingerprint the tested files) and solve the Edition B reverse-DCF margin at $982.73.

PART B — 10-K margin evidence check. Code cannot read management's narrative; the AI reads the FY2026 MD&A and returns verifiable evidence on whether management describes drivers that could move merchandise gross margin toward the required margin. Deterministic code — not the AI — decides how the evidence is used.
B1. ai/genai_client.py call_genai(): Purdue GenAI Studio, temperature 0, null-response retries, every call logged without the key.
B2. Extract Item 7 MD&A to a frozen text file (STOP if it can't be isolated).
B3. ai/margin_evidence.py check_margin_evidence(): JSON claims with verbatim quotes. GUARD: schema; every quote verbatim in the MD&A; every number in the source; reject the output if most claims fail; downgrade an unsupported "supports_material_expansion". Decision rule: decision scenario stays BASE unless the guarded label supports expansion. The AI never changes a model number.
B4. Frozen replay so the app works without a key. B5. Manual protocol fallback. B6. Offline guard tests.
B7. Run it live twice; do NOT edit the guard to make a failing output pass.
B8. Page 3 section and README AI statement.
```

Follow-up after SEC blocked automated downloads (I downloaded the filing manually in Chrome):

```
I saved the official 10-K from EDGAR in Chrome (manual download, 2026-12-07). Copy it into data/edition_b/, record the manual download in the sidecar, run the accession/filing-date check and the five-figure cross-check, and if both pass, extract Item 7 and continue Part B.
```

## Prompt 6 and 6b — guard fixes and the chatbot

```
PART A — Number-word defect: the guard rejected a verbatim quote ("three basis points"). Fix number words generally, keep the original run files unchanged, and document the false rejection. Add a 3-run consistency check that keeps the most conservative label.

PART B — "Ask the analyst": grounding facts built only from existing outputs; system prompt: answer only from the facts, cite fact ids, never give investment advice, never state the committee's decision. Chat guard: valid JSON; cited ids exist; every number traces to a cited fact with only rounding allowed; advice questions refused without an API call. Frozen replay for no-key use. Do NOT tune the guard to make a specific answer pass; report defects.
```

```
Prompt 6b: identifiers such as "10-K" must not count as figures; split the hurdle price and the optimizer entry price into self-describing facts; re-ask the two affected replay questions with a v2 prompt and keep the v1 answers as history.
```

## Prompt 7 — Locked Record 1, attribution, audit and cold run

```
PART 1 — Verify my prediction exists at commit 3deb079 and no model code changed since; run DGS10 4.99% → 3.99% end to end; table Output | Before | Predicted (verbatim) | Actual | hits; factual diagnosis of misses; leave "What I learned" for me.
PART 2 — Shapley attribution of the A→B change. PART 3 — Numbers audit with a mutation self-test. PART 4 — review.sh. PART 5 — Limitation follow-through from my AI challenge. PART 6 — Evidence graph and failure-budget candidates (I select three). PART 7 — Clean-room cold run. PART 8 — Interim README.
```

## Prompt 8 — Locked Record 2

```
PART 1 — Independence checks: my prediction exists at commit 18512bb (2026-12-07 19:49 EST) and changed only that file; no model code changed since; search all history for any earlier 2.5% terminal-growth run and report honestly.
PART 2 — Run terminal growth 3.0% → 2.5% (Edition B, everything else frozen).
PART 3 — docs/locked-record-2.md with the comparison table and my placeholder.
PART 4 — Reclassify Record 1 as a supporting test, with a placeholder for my disclosure.
```

## Prompt 9 and 9b — coverage, Decision Map, trigger monitor, chatbot evaluation

```
PART 1 — Classify every audited figure and report financial coverage (target ≥ 90%); do not delete content to raise the metric.
PART 2 — Decision Map: margin × terminal growth, full loop per cell, invalid cells flagged, never filled in.
PART 3 — Trigger monitor with validated inputs, no silent clamping.
PART 4 — 20-question chatbot evaluation plus 10 planted bad answers; do not edit the guard or prompt to improve the score.
```

```
Prompt 9b — Chat guard v2 fixes three defect classes generally (number words used as labels, hyphenated units, series identifiers), keeps v1 results, reruns the evaluation, and sets the trigger monitor's default to the frozen model base.
```

## Prompt 10 — final documents

```
My human-authored files are docs/locked-record-prediction.md, docs/locked-record-2-prediction.md, docs/ai-challenge-kayla.md and docs/kayla-authored-decisions.md — never edit them. When my words appear elsewhere, copy them VERBATIM and attribute them to me; never paraphrase my recommendation or verdict. Every figure must pass the numbers audit.
PART 1 — Fill placeholders with my words. PART 2 — Decision memo (≤ 2 pages). PART 3 — Validation and AI-use record. PART 4 — Launch-post draft. PART 5 — Final README. PART 6 — Submission manifest from the course checklist. PART 7 — review.sh.
```

## Prompt 11 — visible output and decision frame

```
PART 1 — Capture full-page screenshots of every page and build docs/visible-output.md.
PART 2 — Add a Decision frame table to the memo (intended user, action, horizon, constraints, valuation editions, committee ask) within two pages.
PART 3 — Clarify that the system's Edition A/B are valuation dates, not the course's AI-boundary editions.
```

## Prompt 12 — fixes from my Project 2 feedback

```
Prompt 12 — fixes from my Project 2 grading feedback. Never edit my four human-authored files or change my wording.
PART 1 — First-person voice everywhere: replace third-person or leftover AI wording about me ("Written by Kayla Holliger", "the student's", "Kayla supplied", "She compared", "CANDIDATES — analyst to select") with my own voice; remove any placeholder or instruction-to-me text.
PART 2 — Mandate source and owner: cite where the six-fund mandate came from (Lab 13/14) and state that I act as the analyst for the committee that owns the six-fund core.
PART 3 — Data sources and terms: for each bundled source, what is bundled, its as-of date, the provider's terms page, and that frozen copies are included only so the project reproduces; no legal conclusions.
PART 4 — Stress the cushion my recommendation rests on: the recommended portfolio's return cushion and the uniform estimate cut at which it fails 8%, the same for the historical-mode portfolio, and the COST price declines to the hurdle and entry prices. Keep "Historical" as the Page 2 default (no auto-pick) but label the mode my recommendation uses, and show the recommended portfolio on Page 3.
PART 5 — Link this key-prompts file. PART 6 — Rebuild, re-capture screenshots, run ./review.sh.
```

Result: voice changes recorded file by file; mandate cited to Lab 13 and Lab 14; recommended portfolio cushion 0.3063 points (historical-mode portfolio 0.1170 points); COST would need to fall 70.48% to the hurdle price and 74.41% to the entry price; review.sh passed.
