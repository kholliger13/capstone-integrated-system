AI use: I used OpenAI Codex to build, test and document this system and Claude (Anthropic) to plan the design and write my Codex prompts. Purdue GenAI Studio (model: gpt-oss:120b) reads Costco's FY2026 10-K MD&A to find evidence on gross-margin drivers; a deterministic guard verifies every quote and number before use, and an 'Ask the analyst' chatbot answers committee questions only from the system's own outputs; a guard blocks any number it cannot trace. The analysis and the decision are mine. Education, not investment advice.

# Integrated Financial Analysis System

From the checkout root, using Python 3.13:

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m streamlit run app.py
```

Edition A uses the frozen ALFRED DGS10 snapshot for the October 8, 2025
decision. The app and tests run without an API key.

[Source files, open repairs, and the Edition A comparison](docs/reuse-and-repairs.md)

Edition B uses FY2026 actuals, forecasts FY2027–FY2031, and values Costco
as of October 29, 2026. The Valuation page reads the committed handoff.
Regenerate both editions from the frozen inputs with
`python -m corporate.valuation_output`.

[Edition A forecast accuracy](docs/edition-a-vs-fy2026-actuals.md) ·
[Edition B roll-forward](docs/edition-b-roll-forward.md)

The Committee page compares evidence and conditional entry prices. The
recommendation fields are reserved for the analyst. Refresh the trust
scorecard for the current checkout with `python tools/build_scorecard.py`.
The scorecard records the tested code and input fingerprint. It stays current
when the report is committed and becomes stale when a tested file changes.
The tested commit is shown for reference.

The Committee page replays frozen AI evidence with no API key. Set the
optional `GENAI_API_KEY` in the environment or local `.env` to enable
**Re-run live**. The [manual evidence protocol](docs/ai-manual-protocol.md)
uses the same deterministic guard.

**Ask the analyst** uses a frozen fact set and replay without a key.
With a key, live questions use Purdue GenAI Studio and are checked
before display. A blocked answer is available collapsed for review.
Local interaction logs are gitignored. Refresh the facts with
`python tools/build_facts.py` before rebuilding the scorecard.
