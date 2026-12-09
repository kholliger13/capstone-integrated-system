import streamlit as st

from investment.satellite import MODES, TICKERS, run_comparison
from investment.valuation_handoff import ALLOCATIONS, DECISION_DATES, HORIZONS, SCENARIOS

st.title("Portfolio")
edition = st.radio("Valuation edition", ("B", "A"), horizontal=True)
decision = DECISION_DATES[edition]
st.caption(f"Decision date {decision} · Valuation Edition {edition}")
mode = st.radio("COST return source", MODES, horizontal=True)
st.markdown("**My recommendation uses the DCF-implied mode: 0% direct COST (see Committee → My recommendation).**")
left, middle, right = st.columns(3)
scenario = left.selectbox("Valuation scenario", SCENARIOS, index=1, format_func=str.title)
allocation = middle.selectbox("Lease-interest allocation (USD millions)", ALLOCATIONS)
horizon = right.selectbox("Convergence horizon (years)", HORIZONS, index=1)
window = st.selectbox("Historical return window", ("all", 36), format_func=lambda option: (
    "All months" if option == "all" else "Last 36 months"
))

try:
    result = run_comparison(edition, scenario, allocation, horizon, window=window)
except (ValueError, OSError, KeyError) as error:
    st.error(str(error))
    st.stop()

if edition == "A":
    st.warning("Edition A is a retrospective comparison. The shared portfolio price window and QQQ holdings were unavailable at the October 2025 decision date.")

if result["disagree"]:
    history = result["portfolios"]["Historical"]["direct"]
    dcf = result["portfolios"]["DCF-implied"]["direct"]
    st.warning(
        f"Components disagree. The historical return selects {history:.0%} direct COST, "
        f"while the DCF-implied return selects {dcf:.0%}. The system does not auto-pick a mode."
    )
else:
    agreed = result["portfolios"][mode]["direct"]
    st.caption(f"Both return sources select {agreed:.0%} direct COST for this comparison.")

st.subheader("Portfolio weights and mandate")
st.caption("Minimum volatility on a 5-point grid, with an 8% annual return objective, 20% minimum LQD + TLT, and a 5% COST issuer cap through QQQ.")
selected = result["portfolios"][mode]
portfolios = {
    f"Constrained, COST eligible ({mode})": selected,
    "Constrained, six funds": result["core"],
    "Equal weight, six funds": result["equal"],
    "Inverse volatility, six funds": result["inverse_vol"],
}
st.table([
    {
        "Portfolio": label,
        **{ticker: f"{portfolio['weights'][ticker]:.2%}" for ticker in TICKERS},
        "Annual return": f"{portfolio['return']:.2%}",
        "Annual volatility": f"{portfolio['volatility']:.2%}",
        "LQD + TLT": f"{portfolio['reserve_weight']:.2%}",
        "Mandate": "Pass" if portfolio["mandate_pass"] else "Fail",
    }
    for label, portfolio in portfolios.items()
])
st.caption(f"Grid mixes tested per return mode: {result['mixes_tested'][mode]:,} with COST eligible. The six-fund grid tested {result['core_mixes_tested']:,}.")

st.subheader("COST issuer exposure")
st.table([
    {"Portfolio": label, "Direct": f"{portfolio['direct']:.4%}",
     "Indirect through QQQ": f"{portfolio['indirect']:.4%}", "Total": f"{portfolio['total']:.4%}"}
    for label, portfolio in portfolios.items()
])
holdings = result["holdings"]
st.caption(
    f"Invesco QQQ Form N-PORT · COST {holdings['percentage_of_net_assets']:.6f}% of net assets "
    f"as of {holdings['as_of']}, filed {holdings['published']}. The issuer cap uses that dated snapshot."
)

st.subheader("COST return inputs")
st.table([
    {"Input": "Historical arithmetic annual return", "Value": f"{result['historical']:.4%}"},
    {"Input": f"DCF-implied compound annual return ({horizon} years)", "Value": f"{result['compound']:.4%}"},
    {"Input": "Historical annualized volatility", "Value": f"{result['volatility']:.4%}"},
    {"Input": "DCF-implied arithmetic annual return", "Value": f"{result['arithmetic']:.4%}"},
])
st.caption("Conversion uses compound annual return + ½ × annualized historical volatility². Risk inputs use the same historical window in both modes.")
st.caption(
    f"Yahoo adjusted monthly closes in USD · data/prices.csv and data/edition_b/cost_monthly_adjusted_close.csv "
    f"· month-start labels {result['history_start']} through {result['history_end']} "
    f"· {result['monthly_returns']} monthly returns."
)
valuation = result["valuation"]
st.caption(
    f"DCF-implied source · data/handoff/valuation_output.json · Edition {edition}, "
    f"{scenario}, allocation {allocation}, {horizon} years · DCF price ${valuation['price']:.2f} "
    f"USD/share as of {valuation['price_date']} · {valuation['price_source']}."
)
