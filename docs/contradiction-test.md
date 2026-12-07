# Cross-component contradiction test

All 59 monthly returns, five-year convergence horizon. Edition A is retrospective against the same frozen portfolio history and QQQ holdings used for Edition B. The mandate requires an 8% arithmetic annual return, at least 20% in LQD + TLT, and no more than 5% COST exposure including QQQ look-through.

Edition B base at allocation 0 selects 5% direct COST under Historical and 0% under DCF-implied. The components disagree. The system leaves the return-source choice to the user.

| Mode | Edition | Scenario | Lease-interest allocation (USDm) | Direct COST | Annual portfolio return | Annual volatility | Mandate |
|---|---|---|---:|---:|---:|---:|---|
| Historical | A | downside | 0 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | A | downside | 0 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | A | downside | 63 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | A | downside | 63 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | A | base | 0 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | A | base | 0 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | A | base | 63 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | A | base | 63 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | A | upside | 0 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | A | upside | 0 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | A | upside | 63 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | A | upside | 63 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | B | downside | 0 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | B | downside | 0 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | B | downside | 63 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | B | downside | 63 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | B | base | 0 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | B | base | 0 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | B | base | 63 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | B | base | 63 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | B | upside | 0 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | B | upside | 0 | 0% | 8.3063% | 11.4256% | Pass |
| Historical | B | upside | 63 | 5% | 8.1170% | 11.4197% | Pass |
| DCF-implied | B | upside | 63 | 0% | 8.3063% | 11.4256% | Pass |

Direct COST weights differ in 12 of 12 paired comparisons.
