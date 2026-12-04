# Edition B roll-forward assessment

Before the roll-forward, the model reconciled an opening balance sheet dated August 31,
2025 and forecasts FY2026–FY2030. The DCF accepts dates from that opening
through the day before the FY2026 close on August 30, 2026. The existing
October 29, 2026 DGS10 gate succeeded, then the DCF raised its date-range
error before discounting any cash flows. For supported dates, the stub
prorates FY2026 free cash flow and interpolates cash, sales and
finance-lease debt between the FY2025 opening and FY2026 forecast close.
Removing the guard alone would extend that interpolation beyond its
endpoints and leave FY2026 in the explicit discounting loop.

The approved roll-forward is implemented as a separate Edition B configuration. Edition A retains the FY2025 opening and its original valuation date.

1. Keep Edition A's FY2025 opening available. Add a separate FY2026
   opening from the filed financial statements and notes. Reconcile
   sales, fees, the working-capital accounts, cash and investments,
   PP&E, debt, finance and operating leases, other assets and liabilities,
   and equity to the filing. Update opening D&A and lease schedules from
   the FY2026 disclosures. Document any source fields that require a
   definition or allocation decision.
2. Parameterize the opening date, fiscal year and forecast assumptions.
   Advance the five-year forecast to FY2027–FY2031, and document how
   the existing growth and margin scenarios and the 0/63 lease-interest
   sensitivities carry over before applying them to a new base.
3. Start the stub at August 30, 2026 and prorate FY2027 only. October 29
   falls 60 days into the 364-day interval ending August 29, 2027 under
   the model's fiscal calendar. Interpolate the cash and lease bridge
   within that interval and test that every included cash flow has a
   positive discount period.
4. Use the frozen prior-trading-day price and cover-page shares for
   WACC equity weights. Treat the per-share diluted denominator and
   the debt fair-value proxy as separate inputs and trace their
   Edition B definitions to evidence before computing values.
5. Recheck balance-sheet, cash and lease reconciliations across
   scenarios. Run the Edition A regressions before generating any
   Edition B handoff or page comparison.

[SEC FY2026 filing](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm)

The FY2026 Note 5 contractual payments are frozen for reference. The DCF
continues to project lease additions, amortization and principal using
the Edition A forecasting method with FY2026 anchors. The 0 and 63 million
allocation endpoints remain the original sensitivities. Note 5 reports
FY2026 total finance-lease interest of USD 64 million, spread across
interest expense and merchandise costs without a disclosed split.
The FY2026 weighted average diluted share count is the model's per-share
denominator, and the September 29 cover-page count is the WACC equity-weight input.
