# Decision cushions

Edition B decision 2026-10-29, base scenario, zero lease-interest allocation and five-year DCF horizon. I hold the selected weights, covariance, and other mandate checks fixed when I subtract the same annual percentage-point amount from every fund return estimate.

| Mode | Modeled annual return | Return objective | Cushion (pp) | Uniform cut to equality (pp) |
|---|---:|---:|---:|---:|
| Historical | 8.1170% | 8% | 0.1170 | 0.1170 |
| DCF-implied | 8.3063% | 8% | 0.3063 | 0.3063 |

Equality meets the return objective. A uniform cut greater than the exact boundary puts the fixed mix below the objective. The displayed boundaries are rounded. This stress holds weights fixed throughout.

| COST threshold | USD per share | Decline from frozen close |
|---|---:|---:|
| Compound return hurdle | $290.08 | 70.48% |
| Optimizer entry price | $251.44 | 74.41% |

I measure both declines from the frozen October 28, 2026 close of **$982.73**. At that close, the only tested Decision Map cell that selects the full COST satellite has **19% merchandise gross margin and 3.5% terminal growth**. The model does not infer the likelihood of that combination.

[Portfolio returns](contradiction-test.md) · [Entry solver](entry-price.md) · [Frozen map](../data/decision_map.json) · [Cushion calculation](../investment/decision_cushions.py)
