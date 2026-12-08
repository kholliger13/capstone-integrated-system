AI use: I used OpenAI Codex to build, test and document this system, and Claude (Anthropic) to plan the design, write my Codex prompts and review my drafts for clarity. Inside the system, Purdue GenAI Studio (gpt-oss:120b) reads Costco's FY2026 10-K MD&A for gross-margin evidence, and an 'Ask the analyst' chatbot answers committee questions only from the system's outputs; deterministic guards verify every quote and number. The analysis and the decision are mine.

Education, not investment advice.

# A great company still has an entry price

Costco is a good test of a question that comes up whenever a company has a loyal following and a strong operating record. How much of that strength is already reflected in the price? For my finance capstone, I wanted to see what happens when a stock valuation and a portfolio optimizer have to answer that question together. I gave them the same candidate, the same decision date, and a rule for counting the Costco exposure the portfolio already gets through QQQ.

## Where the two models disagree

I started with the Costco discounted cash flow model I had built earlier in the course. It takes a forecast of future cash flows and discounts them to a value today. The portfolio starts from a different place. It looks at the historical returns of the funds in the core portfolio, how volatile those returns were, and how they moved together. I connected them through a small file that gives the portfolio a forward return estimate based on the valuation and the price. The portfolio still gets Costco’s volatility and correlations from history. [Valuation handoff](../data/handoff/valuation_output.json) · [Interface audit](interface-audit.md)

That connection made the disagreement visible. The optimizer gave Costco a full satellite allocation when it used the historical return. It assigned zero direct weight when it used the return implied by the DCF. Both portfolios met the mandate, and their estimated volatility was nearly identical. You could look at either optimizer result on its own and miss how much depended on the choice of return estimate. [Cross-component test](contradiction-test.md)

## A price becomes a question you can test

I wanted a way to say what would have to change. The system calculates two thresholds. The return hurdle asks where the modeled compound return reaches the objective. The optimizer entry price asks where Costco actually earns a place in the portfolio under its constraints. A stock can clear one threshold before it clears the other. A lower stock price also changes the market value of equity used in the discount rate, so the system reruns the valuation and portfolio calculation as it searches for a price. [Entry-price diagnostics](entry-price.md)

I used the same idea to look at assumptions. The Decision Map changes merchandise gross margin and long-run growth together. It shows how far those assumptions have to move before the optimizer includes Costco at the frozen price. Seeing a cell where the allocation changes tells me what evidence to look for. The grid itself gives me no reason to expect that combination. [Frozen Decision Map](../data/decision_map.json)

## Where AI helped, and what the checks missed

A filing can tell me what management says about merchandise margins. The DCF has no way to pick those passages out of the text. I used Purdue GenAI Studio to find quotes in Costco’s filing and a deterministic guard to check the quotes and numbers against the source. I challenged a verified claim about core merchandise margin because the scale of that gain was small next to the overall margin change implied by the frozen price. The fact that a quote is real settles only one part of the question. [My AI challenge](ai-challenge-kayla.md) · [Validation record](validation-and-ai-use.md)

The chatbot also surfaced a problem in my own checks. It could give a grounded answer and still be blocked when it used a hyphenated unit or named a data series. I kept the earlier evaluation, fixed the defect classes, and ran the same questions again. The guard still missed a planted answer that gave the right number for the wrong threshold. Now I know a citation check can pass while the answer’s interpretation still needs review. [Chat evaluation](chat-eval.md)

## The test I had to do again

**Written by Kayla Holliger**

My first DGS10 prediction was not independent because my draft included values from a prior model run. I kept the original record intact and treat it as a supporting sensitivity test. For Record 2, I chose a terminal-growth change I had never run, committed my prediction before running it, and checked the repository history for an earlier run of the same change. The history search found none.

In the submitted test I lowered terminal growth while keeping the other inputs fixed. The forecast value and entry threshold moved, the discount rate at the frozen close stayed fixed, and the allocation stayed the same. Running the system through that change made it easier for me to see which assumptions drive value and which changes are large enough to affect the portfolio. [Submitted locked record](locked-record-2.md) · [Supporting sensitivity test](locked-record.md)

Education, not investment advice.
