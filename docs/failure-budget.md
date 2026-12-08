AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# Failure budget

**Written by Kayla Holliger**

| Risk | Evidence | Decision impact | Decisive test | My response |
|---|---|---|---|---|
| Terminal value concentration | Terminal value accounts for about 77% of base-case enterprise value. The locked growth cut lowered intrinsic value by about $16. | Growth matters to the price I would pay. In the tested Decision Map, Costco entered at the frozen price only when 3.5% growth was paired with a 19% merchandise gross margin. | Exists. The locked growth test measured the effect of lowering growth, and the Decision Map tested which combinations would change the allocation. Neither establishes that the reversal case is plausible. | Use the map to identify the conditions that would change the decision, and require evidence for both assumptions before relying on that case. |
| Operating assumptions carried forward from Edition A | Edition B updates the financial starting point and carries forward the operating assumptions. Reported merchandise gross margin was about 11.1%, well below the 19% in the tested reversal case. | Better margins could bring the entry price closer to the frozen close. The tested reversal required a much higher margin together with faster terminal growth. | Missing. The Decision Map shows what would have to change. I still need independently supported forward operating assumptions to judge whether that combination is credible. | Revisit sales, margins, and capex with each new 10-K, and rerun the optimizer when the evidence supports changing those inputs. |
| Historical versus DCF return choice | With the same portfolio constraints, the historical return selects 5% direct COST and the DCF-implied return selects 0%. | This is the risk that actually flipped the allocation at the frozen price. | Exists. The cross-component test reproduces the flip. It leaves open which return estimate is more credible going forward. | Show both results, explain which return I rely on for this decision, and revisit that choice if new evidence supports a different forward return. |

See the [candidate list](failure-budget-candidates.md) for the risks considered, including those outside the final selection.
