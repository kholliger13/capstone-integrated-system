# Locked Changed-Input Record 2

## Independence checks

- **Prediction commit.** [Kayla’s AI-off prediction at commit 18512bb](https://github.com/kholliger13/capstone-integrated-system/blob/18512bbc3323d13c9b3bf935a750ae3dd6930be8/docs/locked-record-2-prediction.md) is timestamped December 7, 2026, 19:49:24 EST. `git diff-tree --no-commit-id --name-status -r 18512bb` returned only `A docs/locked-record-2-prediction.md`.
- **Pre-run code and data.** HEAD was `18512bb`. `git diff --stat 18512bb HEAD -- corporate/ investment/ data/ tools/` returned no output. These checks were recorded before implementing or running the experiment.
- **Earlier-run search.** The pre-run search covered all 42 commits reachable from repository refs and 179 unique tracked file versions, including AI runs, chat records and docs. It searched full file contents for terminal growth near `2.5%`, `2.50%`, `0.025` and `.025`, including across line breaks. The only contextual match was the prediction itself. A broader history search also found the earlier 2.5% of sales **capex** stress in commit `3336f0b`. **Exact earlier Edition B run at 2.5% terminal growth: none found.** The check covers repository evidence available before the run.
