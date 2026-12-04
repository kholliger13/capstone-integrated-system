import json

import streamlit as st

from corporate.valuation_output import HORIZONS, OUTPUT

st.title("Costco valuation")
editions = json.loads(OUTPUT.read_text())["editions"]
edition = st.radio("Edition", ("A", "B"), horizontal=True)
result = editions[edition]
decision = result["decision_date"]
rate = result["risk_free"]
st.caption(f"Decision and valuation date {decision} · Fiscal base {result['fiscal_base_date']}")
if edition == "B":
    st.write("Edition B: same operating assumptions, new base year and market inputs")
    st.caption("FY2026 10-K filed October 7, 2026. Opening balance sheet p. 39, "
               "income statement p. 37, cash flows p. 41, debt Note 4, and leases Note 5.")
    st.caption("Beta and ERP carried over from Edition A, not re-estimated. "
               "Lease-interest allocations of USD 0 and 63 million are the Edition A sensitivities.")
else:
    st.caption("Project 1 as-built used a 4.13% risk-free rate. "
               "Edition A uses the prior-day ALFRED vintage.")

st.write(
    f"Risk-free rate as of {decision} · ALFRED {rate['series']} · "
    f"observation {rate['observation_date']} · vintage {rate['vintage_date']} · {rate['value_percent']:.2f}%"
)
st.caption(f"Comparison price ${result['price']:,.2f} USD/share on {result['price_date']} · {result['price_source']}")
if edition == "B":
    st.caption(
        f"Cover shares {result['shares_outstanding_millions']:.6f} million on 2026-09-29 · "
        f"FY2026 diluted shares {result['diluted_shares_proxy_millions']:.3f} million (Note 9) · "
        f"Debt fair value USD {result['debt_fair_value_millions']:,} million on 2026-08-30 (Note 4)"
    )
st.caption(f"Beta {result['beta']:.6f} · Equity risk premium {result['erp']:.2%} · Edition A inputs")
st.metric(f"WACC as of {decision}", f"{result['wacc']:.6%}")
st.metric(f"Cost of equity as of {decision}", f"{result['cost_of_equity']:.6%}")

st.subheader("Continuity DCF and implied annual returns")
st.caption(f"As of {decision}. Allocation is historical finance-lease interest in USD millions.")
st.table([
    {
        "Scenario": case.title(),
        "Allocation (USDm)": allocation,
        "Value (USD/share)": f"${values['value_per_share']:,.2f}",
        "Price (USD/share)": f"${result['price']:,.2f}",
        **{
            f"{years}-year return": f"{values['implied_annual_returns'][str(years)]:.2%}"
            for years in HORIZONS
        },
    }
    for case, endpoints in result["scenarios"].items()
    for allocation, values in endpoints.items()
])

st.subheader("A → B change")
a, b = editions["A"], editions["B"]
a_label, b_label = f"A · {a['decision_date']}", f"B · {b['decision_date']}"
comparison = [
    {"Metric": "Risk-free rate", a_label: f"{a['risk_free']['value_percent']:.2f}%",
     b_label: f"{b['risk_free']['value_percent']:.2f}%",
     "Change": f"{b['risk_free']['value_percent'] - a['risk_free']['value_percent']:+.2f} pp"},
    {"Metric": "WACC", a_label: f"{a['wacc']:.6%}", b_label: f"{b['wacc']:.6%}",
     "Change": f"{100 * (b['wacc'] - a['wacc']):+.6f} pp"},
    {"Metric": "Price (USD/share)", a_label: f"${a['price']:,.2f}", b_label: f"${b['price']:,.2f}",
     "Change": f"{b['price'] - a['price']:+.2f} USD"},
]
for case, endpoints in a["scenarios"].items():
    for allocation, a_endpoint in endpoints.items():
        b_endpoint = b["scenarios"][case][allocation]
        a_value, b_value = a_endpoint["value_per_share"], b_endpoint["value_per_share"]
        a_return = a_endpoint["implied_annual_returns"]["5"]
        b_return = b_endpoint["implied_annual_returns"]["5"]
        label = f"{case.title()} · allocation {allocation}m"
        comparison.extend([
            {"Metric": f"{label} · value (USD/share)", a_label: f"${a_value:,.2f}",
             b_label: f"${b_value:,.2f}", "Change": f"{b_value - a_value:+.2f} USD"},
            {"Metric": f"{label} · 5-year annual return", a_label: f"{a_return:.2%}",
             b_label: f"{b_return:.2%}", "Change": f"{100 * (b_return - a_return):+.2f} pp"},
        ])
st.table(comparison)
