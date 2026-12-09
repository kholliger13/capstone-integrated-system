AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Capstone submission manifest — draft

Evidence snapshot: `f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d`. GitHub links will resolve after the snapshot is pushed. Instructional-team access remains unverified.

[Course checklist](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/major-project-student-checklist.md) · [Capstone brief](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/projects/capstone-integrated-financial-analysis-system.md) · [Submission architecture](https://github.com/CinderZhang/FIN43900-Fall2026/blob/main/PROJECT-SUBMISSION-ARCHITECTURE.md)

| Artifact | Location | Status or evidence |
|---|---|---|
| GitHub repository | [Frozen source tree](https://github.com/kholliger13/capstone-integrated-system/tree/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d) · [README](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/README.md) | Instructional-team access unverified |
| Visible executed output | [App screenshots](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/visible-output.md) · [Committee evidence and decision](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/decision-memo.md#evidence) · [Frozen valuation output](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/data/handoff/valuation_output.json) · [Portfolio results](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/contradiction-test.md) | Material inputs, as-of and decision visible without execution |
| Research evolution | Not required for capstone | Editions retained for internal comparison |
| Decision memo or deck | [Decision memo](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/decision-memo.md) | Attach matching Markdown |
| Validation and AI use | [Validation record](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/validation-and-ai-use.md) · [Locked Changed-Input Record](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/locked-record-2.md) | Attach matching Markdown · [Data sources and terms](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/data-sources-and-licensing.md) |
| Video 1 — Build and AI-output check | YouTube URL: PENDING | Title, duration, timestamps and access: PENDING |
| Corrected transcript for Video 1 | PENDING · `docs/transcript-video-1.txt` | Add GitHub permalink after recording |
| Video 2 — Technical walkthrough | YouTube URL: PENDING | Title, duration, timestamps and access: PENDING |
| Corrected transcript for Video 2 | PENDING · `docs/transcript-video-2.txt` | Add GitHub permalink after recording |
| Video 3 — Committee presentation | YouTube URL: PENDING | Title, duration, timestamps and access: PENDING |
| Corrected transcript for Video 3 | PENDING · `docs/transcript-video-3.txt` | Add GitHub permalink after recording |
| Optional deployed output | Not included | README provides local launch and frozen replay |
| Launch-post draft | [Draft](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/launch-post.md) | Publication optional |
| AI-component pointer | [`check_margin_evidence`](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/ai/margin_evidence.py) · [`guard_evidence`](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/ai/guard.py) · [Validation](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/validation-and-ai-use.md#what-the-ai-does-and-how-it-is-checked) | Includes [AI challenge](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/ai-challenge-kayla.md) and [manual protocol](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/ai-manual-protocol.md) · [Key prompts record](https://github.com/kholliger13/capstone-integrated-system/blob/0f79d4fc2d5d2053ab25f75e44c83bfb588a6321/docs/key-prompts.md) · [System prompt files](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/validation-and-ai-use.md#key-prompts) |

## Video evidence index

| Video | Required moments | Timestamps | Access confirmation |
|---|---|---|---|
| Video 1 | Opening statements, build evolution and consequential change, checked AI output and disposition | PENDING | PENDING |
| Video 2 | Opening statements, repository navigation, integration and finance logic, reproduction, highest-risk test and limitation | PENDING | PENDING |
| Video 3 | Opening statements and live app demo, committee ask, recommendation and system verdict, supporting evidence and reversal triggers | PENDING | PENDING |

The course video format calls for on-camera recordings, captions, and public or unlisted YouTube links.

## Frozen-file checklist

- [x] Memo, validation and AI-use record, launch-post draft, and immutable locked prediction and result are available in the evidence tree.
- [x] Runnable source, pinned dependencies, empty credential example, provenance and frozen output are available.
- [x] Codex clean-room and published follow-up documented in the [cold-run log](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/cold-run-codex.md).
- [ ] Instructional-team access to the pinned GitHub snapshot.
- [x] I reference the partner cold run in [my system verdict](https://github.com/kholliger13/capstone-integrated-system/blob/f40f3ae8caa8cb6eb8b5eec40a2438717315ce1d/docs/kayla-authored-decisions.md#5-system-verdict).
- [ ] Stable YouTube links and verified logged-out access.
- [ ] Captions and transcripts checked against the memo and outputs.
- [ ] Matching memo, validation Markdown, transcripts, manifest and evidence index in Brightspace.
- [ ] Submission package checked for local credential files and secrets.
