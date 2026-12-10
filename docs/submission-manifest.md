AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Capstone submission manifest — draft

Evidence snapshot: `bd4a7d962bca576b6db4efaca8d97c727884f36e`. GitHub links will resolve after the snapshot is pushed. Instructional-team access remains unverified.

[Course checklist](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/major-project-student-checklist.md) · [Capstone brief](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/capstone-integrated-financial-analysis-system.md) · [Submission architecture](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/PROJECT-SUBMISSION-ARCHITECTURE.md)

| Artifact | Location | Status or evidence |
|---|---|---|
| GitHub repository | [Frozen source tree](https://github.com/kholliger13/capstone-integrated-system/tree/bd4a7d962bca576b6db4efaca8d97c727884f36e) · [README](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/README.md) | Instructional-team access unverified |
| Visible executed output | [App screenshots](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/visible-output.md) · [Committee evidence and decision](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/decision-memo.md#evidence) · [Frozen valuation output](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/data/handoff/valuation_output.json) · [Portfolio results](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/contradiction-test.md) | Material inputs, as-of and decision visible without execution |
| Reviewer’s rubric map | [Requirement-to-evidence map](rubric-map.md) | I index the base requirements, rubric criteria and additional evidence. |
| Research evolution | Not required for capstone | Editions retained for internal comparison |
| Decision memo or deck | [Decision memo](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/decision-memo.md) | Attach matching Markdown |
| Validation and AI use | [Validation record](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/validation-and-ai-use.md) · [Locked Changed-Input Record](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/locked-record-2.md) | Attach matching Markdown · [Data sources and terms](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/data-sources-and-licensing.md) |
| FIN 43900 Capstone — Video 1: How I built it with AI | [YouTube](https://youtu.be/pvuti7ScGWo) | 5:22 actual. Approximate transcript indices: 00:03 opening and AI disclosure; 00:03 build and rate repair; 00:03 filing evidence and guard defect; 04:08 chatbot rerun; 04:08 locked-record disclosure and conclusion. |
| Corrected transcript for Video 1 | [transcript-video-1.txt](https://github.com/kholliger13/capstone-integrated-system/blob/a706b400904696a943bbfd90a216778a8818fc57/docs/transcript-video-1.txt) | FIN 43900 Capstone — Video 1: How I built it with AI |
| FIN 43900 Capstone — Video 2: Technical Overview | [YouTube](https://youtu.be/1i_i_fRuS_Y) | 14:03 actual. Approximate transcript indices: 00:02 opening and live review; 00:02 code architecture and handoff; 05:24 return conversion and portfolio contradiction; 05:24 entry solver and AI guards; 10:56 scorecard, locked record and monitoring. |
| Corrected transcript for Video 2 | [transcript-video-2.txt](https://github.com/kholliger13/capstone-integrated-system/blob/a706b400904696a943bbfd90a216778a8818fc57/docs/transcript-video-2.txt) | FIN 43900 Capstone — Video 2: Technical Overview |
| FIN 43900 Capstone — Video 3: Committee presentation | [YouTube](https://youtu.be/5YcVSLMZ4Hw) | 7:01 actual. Approximate transcript indices: 00:02 opening, live app and committee ask; 00:02 quality, valuation and conflicting weights; 00:02 live price-trigger demonstration; 04:36 exposure, limits and reversal triggers; 04:36 system verdict and final recommendation. |
| Corrected transcript for Video 3 | [transcript-video-3.txt](https://github.com/kholliger13/capstone-integrated-system/blob/a706b400904696a943bbfd90a216778a8818fc57/docs/transcript-video-3.txt) | FIN 43900 Capstone — Video 3: Committee presentation |
| Optional deployed output | [Streamlit app](https://kayla-capstone.streamlit.app/) | Frozen replay, no API key. The deployment may need to be woken from sleep. |
| Launch-post draft | [Draft](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/launch-post.md) | Publication optional |
| AI-component pointer | [`check_margin_evidence`](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/ai/margin_evidence.py) · [`guard_evidence`](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/ai/guard.py) · [Validation](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/validation-and-ai-use.md#what-the-ai-does-and-how-it-is-checked) | Includes [AI challenge](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/ai-challenge-kayla.md) and [manual protocol](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/ai-manual-protocol.md) · [Key prompts record](https://github.com/kholliger13/capstone-integrated-system/blob/0f79d4fc2d5d2053ab25f75e44c83bfb588a6321/docs/key-prompts.md) · [System prompt files](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/validation-and-ai-use.md#key-prompts) |

## Video evidence index

| Video | Approximate transcript indices | Access confirmation |
|---|---|---|
| Video 1 | 00:03 opening and AI disclosure; 00:03 build and rate repair; 00:03 filing evidence and guard defect; 04:08 chatbot rerun; 04:08 locked-record disclosure and conclusion | Unlisted; opened logged out by Kayla Holliger on 2026-12-10. |
| Video 2 | 00:02 opening and live review; 00:02 code architecture and handoff; 05:24 return conversion and portfolio contradiction; 05:24 entry solver and AI guards; 10:56 scorecard, locked record and monitoring | Unlisted; opened logged out by Kayla Holliger on 2026-12-10. |
| Video 3 | 00:02 opening, live app and committee ask; 00:02 quality, valuation and conflicting weights; 00:02 live price-trigger demonstration; 04:36 exposure, limits and reversal triggers; 04:36 system verdict and final recommendation | Unlisted; opened logged out by Kayla Holliger on 2026-12-10. |

Captions are enabled. The transcripts have coarse markers, so multiple topics can share the same approximate index.

## Frozen-file checklist

- [x] Memo, validation and AI-use record, launch-post draft, and immutable locked prediction and result are available in the evidence tree.
- [x] Runnable source, pinned dependencies, empty credential example, provenance and frozen output are available.
- [x] Codex clean-room and published follow-up documented in the [cold-run log](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/cold-run-codex.md).
- [ ] Instructional-team access to the pinned GitHub snapshot.
- [x] I reference the partner cold run in [my system verdict](https://github.com/kholliger13/capstone-integrated-system/blob/bd4a7d962bca576b6db4efaca8d97c727884f36e/docs/kayla-authored-decisions.md#5-system-verdict).
- [x] Stable YouTube links and verified logged-out access.
- [x] Captions enabled and corrected transcripts checked against video titles and evidence.
- [ ] Attached memo and validation record in Brightspace. I tick this at submission.
- [ ] Submission package checked for local credential files and secrets.
