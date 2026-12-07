# Manual Item 7 evidence protocol

1. Run `.venv/bin/python tools/guard_manual.py --print-prompt` from the
   checkout root. It prints the exact system and user messages, including
   the frozen Item 7 and both margin inputs. Copy the SYSTEM text to the
   system field if your interface supports it. Use the complete USER text
   as the user message. If the interface offers only one field, paste both
   blocks in order. The versioned user template is
   [margin_evidence_v1.txt](../ai/prompts/margin_evidence_v1.txt).
2. Save the model's raw JSON response without Markdown fences to
   `data/ai_runs/manual_YYYYMMDD-HHMMSS.json`.
3. Run `.venv/bin/python tools/guard_manual.py data/ai_runs/manual_YYYYMMDD-HHMMSS.json --model MODEL_ID`.
   Use the model identifier shown by the interface. The command records the
   same per-claim guard verdict and final assessment as the live path,
   updates `margin_evidence_latest.json`, and exits nonzero if the whole
   output is rejected. The raw manual file remains separate.
4. Open Committee to review the replay. A manual replay records the model
   identifier you supply and the exact local prompt hash. The operator is
   responsible for pasting the prompt into the external interface.

The guard checks JSON structure, verbatim quotations after normalization
and cited numeric tokens against the frozen Item 7. It rejects unsupported
claims and requires two distinct verified increase claims explicitly
about gross margin or merchandise costs before retaining
`supports_material_expansion`. Text and number verification do not
establish the economic sufficiency of a claim. The committee starts
with BASE and also displays UPSIDE as credible when that assessment
survives. The evidence does not change a valuation input.

Live margin checks run three times with identical messages and report
agreement. The system uses the most conservative guarded label in the
order `does_not_support`, `insufficient_evidence`, then
`supports_material_expansion`. A rejected run contributes
`insufficient_evidence`. A manual replay records its single guarded run.
