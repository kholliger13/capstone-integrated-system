# Costco reverse DCF, Edition B

Decision October 29, 2026. Target is the frozen October 28 unadjusted close,
**$982.73 per share** at display precision. The solver uses the full frozen
price of $982.7299804688. WACC stays at **8.812082%** because the target
price and financing weights stay fixed.

The only variable is one merchandise gross margin for FY2027–FY2031.
All other Edition B assumptions and the continuity terminal convention
are fixed. This uses the original Project 1 method. It checks for a
strictly increasing value across 21 equally spaced points from the
11.1244% base margin through 20%, requires the target to be bracketed,
and bisects to a price tolerance of $0.000001 per share. Both endpoints
passed those checks.

| Historical lease-interest allocation (USD millions) | Value at base margin | Value at 20% margin | Required gross margin | Increase vs model base | Matched price |
|---|---:|---:|---:|---:|---:|
| 0 | $269.25 | $1,174.95 | 18.1163% | +6.9919 pp | $982.729980 |
| 63 | $271.41 | $1,177.11 | 18.0951% | +6.9707 pp | $982.729981 |

FY2026 reported merchandise gross margin was **11.0911%**, calculated
from FY2026 net sales and merchandise costs on p. 37 of the 10-K. The
frozen Project 1 Edition A comparison is **17.1146%** at zero allocation,
with its own decision date, price and WACC. The reverse DCF holds the
other drivers fixed and measures the margin that matches the target
under those assumptions.

[Frozen closing price](../data/edition_b/cost_dcf_close.csv) ·
[FY2026 actuals](../data/edition_b/fy2026_actuals.json) ·
[Edition A reverse DCF](../data/committee/costco_project1_reverse_dcf.md)
