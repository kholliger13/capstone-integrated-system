# Edition A → B driver attribution

Base scenario, zero lease-interest allocation, five-year compound implied return. The decomposition follows the Project 2 Shapley method. Start at Edition A, switch each factor to Edition B in all possible orders, record each marginal change, and average across orders. The share-price switch updates both the market capitalization weight in WACC and the denominator of the implied return.

To keep hybrid valuations inside the modeled fiscal stub, timing switches elapsed days from 38 to 60 relative to the opening fiscal date of whichever base is active. The base-year switch updates the fiscal calendar, financial statements, debt, leases and share counts. The rate switch uses the two frozen gate outputs. This is a model decomposition under that timing convention.

| Driver | Value change (USD/share) | Compound return change (pp) |
|---|---:|---:|
| Risk-free rate | -37.823367 | -1.753324 |
| Share price | -0.280604 | -1.223958 |
| FY2026 base-year roll-forward | +41.454516 | +2.610926 |
| Valuation timing | +0.943872 | +0.059462 |
| **Total** | **+4.294417** | **-0.306894** |

Edition A: $264.95/share and -15.6359%. Edition B: $269.25/share and -15.9428%. The unrounded parts match the total in both measures.

## All orderings

Each cell reports marginal USD/share and percentage points as a pair. The columns identify the driver, regardless of its position in the ordering.

| Ordering | Rate | Price | Base year | Timing |
|---|---:|---:|---:|---:|
| rate → price → base → timing | -35.617925 / -1.786880 | -0.242011 / -1.191738 | +39.183166 / +2.610997 | +0.971187 / +0.060728 |
| rate → price → timing → base | -35.617925 / -1.786880 | -0.242011 / -1.191738 | +39.303901 / +2.611389 | +0.850452 / +0.060336 |
| rate → base → price → timing | -35.617925 / -1.786880 | -0.281103 / -1.229825 | +39.222257 / +2.649084 | +0.971187 / +0.060728 |
| rate → base → timing → price | -35.617925 / -1.786880 | -0.281600 / -1.230681 | +39.222257 / +2.649084 | +0.971684 / +0.061584 |
| rate → timing → price → base | -35.617925 / -1.786880 | -0.242440 / -1.192588 | +39.303901 / +2.611389 | +0.850880 / +0.061185 |
| rate → timing → base → price | -35.617925 / -1.786880 | -0.281600 / -1.230681 | +39.343062 / +2.649482 | +0.850880 / +0.061185 |
| price → rate → base → timing | -35.582209 / -1.761210 | -0.277727 / -1.217408 | +39.183166 / +2.610997 | +0.971187 / +0.060728 |
| price → rate → timing → base | -35.582209 / -1.761210 | -0.277727 / -1.217408 | +39.303901 / +2.611389 | +0.850452 / +0.060336 |
| price → base → rate → timing | -39.958725 / -1.722849 | -0.277727 / -1.217408 | +43.559681 / +2.572635 | +0.971187 / +0.060728 |
| price → base → timing → rate | -40.029478 / -1.719995 | -0.277727 / -1.217408 | +43.559681 / +2.572635 | +1.041941 / +0.057874 |
| price → timing → rate → base | -35.645247 / -1.758190 | -0.277727 / -1.217408 | +39.303901 / +2.611389 | +0.913490 / +0.057315 |
| price → timing → base → rate | -40.029478 / -1.719995 | -0.277727 / -1.217408 | +43.688132 / +2.573194 | +0.913490 / +0.057315 |
| base → rate → price → timing | -40.000082 / -1.748045 | -0.281103 / -1.229825 | +43.604414 / +2.610248 | +0.971187 / +0.060728 |
| base → rate → timing → price | -40.000082 / -1.748045 | -0.281600 / -1.230681 | +43.604414 / +2.610248 | +0.971684 / +0.061584 |
| base → price → rate → timing | -39.958725 / -1.722849 | -0.322460 / -1.255021 | +43.604414 / +2.610248 | +0.971187 / +0.060728 |
| base → price → timing → rate | -40.029478 / -1.719995 | -0.322460 / -1.255021 | +43.604414 / +2.610248 | +1.041941 / +0.057874 |
| base → timing → rate → price | -40.070910 / -1.745153 | -0.281600 / -1.230681 | +43.604414 / +2.610248 | +1.042512 / +0.058692 |
| base → timing → price → rate | -40.029478 / -1.719995 | -0.323032 / -1.255839 | +43.604414 / +2.610248 | +1.042512 / +0.058692 |
| timing → rate → price → base | -35.681027 / -1.783820 | -0.242440 / -1.192588 | +39.303901 / +2.611389 | +0.913982 / +0.058125 |
| timing → rate → base → price | -35.681027 / -1.783820 | -0.281600 / -1.230681 | +39.343062 / +2.649482 | +0.913982 / +0.058125 |
| timing → price → rate → base | -35.645247 / -1.758190 | -0.278219 / -1.218218 | +39.303901 / +2.611389 | +0.913982 / +0.058125 |
| timing → price → base → rate | -40.029478 / -1.719995 | -0.278219 / -1.218218 | +43.688132 / +2.573194 | +0.913982 / +0.058125 |
| timing → base → rate → price | -40.070910 / -1.745153 | -0.281600 / -1.230681 | +43.732944 / +2.610816 | +0.913982 / +0.058125 |
| timing → base → price → rate | -40.029478 / -1.719995 | -0.323032 / -1.255839 | +43.732944 / +2.610816 | +0.913982 / +0.058125 |

[Reproduction script](../tools/attribution_a_to_b.py) · [Endpoint and reconciliation test](../tests/test_attribution_a_to_b.py)
