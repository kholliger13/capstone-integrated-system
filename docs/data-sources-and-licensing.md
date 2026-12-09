# Data sources and terms

I include frozen source copies and extracts only to reproduce this course project. The provider pages below describe their terms and access policies.

| Provider | Files and coverage | As of | Terms and source |
|---|---|---|---|
| Yahoo Finance via yfinance | [Six-fund adjusted closes](../data/prices.csv), [COST adjusted closes](../data/edition_b/cost_monthly_adjusted_close.csv), and [COST unadjusted close](../data/edition_b/cost_dcf_close.csv) | Monthly bars from October 2021 through September 2026. Edition B uses the October 28, 2026 daily close. | [Yahoo Terms of Service](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html) · [COST history](https://finance.yahoo.com/quote/COST/history/) |
| Federal Reserve Bank of St. Louis, FRED/ALFRED | [DGS10 vintage CSVs and capture sidecars](../data/rates_source_vintages/) | Edition A uses the October 7, 2025 vintage. Edition B uses the October 28, 2026 vintage. The folder also preserves test vintages. | [FRED Services terms](https://fred.stlouisfed.org/legal/terms/) · [DGS10 series](https://fred.stlouisfed.org/series/DGS10) |
| SEC EDGAR and Company Facts | [Frozen Costco annual filing](../data/edition_b/sec-fy2026-10k.html), [filing mirror](../data/edition_b/cost-fy2026-filing-mirror.html), [FY2026 statement inputs](../data/edition_b/fy2026_actuals.json), [Item 7 extract](../data/edition_b/mdna_fy2026.txt), and [reported quality-check figures](../data/committee/COST_numbers.md). The full Company Facts API response is not bundled. | Fiscal year ended 2026-08-30. The filing date is 2026-10-07. The quality-check extract records its own source dates. | [SEC website and data-access policy](https://www.sec.gov/privacy.htm) · [EDGAR APIs and Company Facts](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) |
| Invesco QQQ Trust via SEC EDGAR | [COST holding extracted from the trust's Form N-PORT](../data/portfolio/qqq_nport_2026-06-30.json) and [source metadata](../data/portfolio/qqq_nport_2026-06-30.metadata.json) | Holdings dated 2026-06-30, filed 2026-08-28. | [Invesco terms of use](https://www.invesco.com/dam/jcr%3A3e07df23-a13f-4977-8864-7ff3c4d39489/Invesco.com%20Terms%20of%20Use%202020.pdf) · [SEC website policy](https://www.sec.gov/privacy.htm) |

## Refreshing the Yahoo comparison files

Yahoo Finance data is subject to Yahoo's terms. I claim no redistribution rights.

After installing the README dependencies, a reviewer can request a fresh comparison copy with the repository's [download tool](../tools/download_prices.py). The destination must be a new directory. The app and review continue to use the frozen files in `data/`.

```sh
python tools/download_prices.py --output-dir .venv/yahoo-price-comparison
```

The tool asks Yahoo for the same tickers, windows and fields. Adjusted history may change after the original capture.
