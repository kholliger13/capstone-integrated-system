import streamlit as st

from corporate import COST_project1_revised as model
from corporate.risk_free import load_risk_free_rate

decision = model.EDITION_A_DATE
st.title("Costco valuation")
st.caption(f"Edition A decision date and valuation as of {decision}")

rate = load_risk_free_rate(decision)
st.write(
    f"Risk-free rate as of {decision} · ALFRED {rate.series} · "
    f"observation {rate.observation_date} · vintage {rate.vintage_date} · {rate.percent:.2f}%"
)
wacc = model.calculate_wacc(decision, risk_free_override=rate.decimal)
st.metric(f"WACC as of {decision} (%)", f"{wacc:.6%}")
st.metric(f"Cost of equity as of {decision} (%)", f"{model.calculate_cost_of_equity(rate.decimal):.6%}")

scenarios = model.run_scenarios(decision, wacc=wacc)
st.subheader("Continuity DCF by scenario")
st.caption(f"Values and comparison price as of {decision}. Historical finance-lease interest allocation is in USD millions.")
st.table([
    {
        "Scenario": case.title(),
        "Value at 0 allocation (USD/share)": f"${record['allocation_endpoints']['0']['valuation']['per_share']:,.2f}",
        "Value at 63 allocation (USD/share)": f"${record['allocation_endpoints']['63']['valuation']['per_share']:,.2f}",
        "Price (USD/share)": f"${model.VALUATION['price']:,.2f}",
    }
    for case, record in scenarios.items()
])
st.caption(
    f"Project 1 as-built vs point-in-time as of {decision}. The risk-free rate "
    "moves from 4.13% to 4.18% when the model uses the latest observation in the "
    "prior-day vintage. See docs/reuse-and-repairs.md for the valuation impact."
)
