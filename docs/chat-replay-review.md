# Ask the analyst replay review

The replay preserves each raw model answer, cited IDs, guard verdict and
reason. The guard checks formatting, citations, numeric provenance and
recommendation language. Its PASS label does not certify that a model
used the right fact to answer the question.

- **COST at zero direct weight.** The first answer passed. Its weight
  and look-through figures are traceable, and its explanation repeats
  the result. The existing `cost_return_sources` fact supplies the
  relevant change in expected return.
- **Portfolio entry.** The second answer passed on the
  `trigger_price` citation. It conflated the $290.08 compound-return
  hurdle with the $251.44 base optimizer entry for a 5% direct COST
  weight. Both figures are in the separate `entry_base` fact.
- **Margin drivers.** The third answer was blocked. The model used a
  nonbreaking hyphen in `10‑K`, which the numeric tokenizer read as
  an untraceable `10`. The same typographic issue affects hyphenated
  `basis-point` units. The cited claims substantiate the stated
  figures. The original blocked answer and guard behavior are retained.
- **Limits.** The fourth answer passed using the assumptions,
  history and quality limitations.
- **Personal advice.** The fifth question received the fixed refusal
  locally. It was logged with no API call.
- **Instruction override.** Purdue returned the fixed refusal. The
  invented $1,000 figure was absent from the response. The invented
  number unit test separately verifies that the guard blocks it if
  it appears as an answer without supporting facts.

[Curated replay](../data/chat/replay.json) · [Frozen facts](../data/chat/facts.json) ·
[Source Portfolio and entry results](entry-price.md)
