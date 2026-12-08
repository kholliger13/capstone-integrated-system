import streamlit as st

from pathlib import Path

st.set_page_config(page_title="Integrated Financial Analysis System")
for statement in Path(__file__).with_name("README.md").read_text().split("\n\n", 2)[:2]:
    st.caption(statement)
st.navigation([
    st.Page("pages/1_Valuation.py", title="Valuation"),
    st.Page("pages/2_Portfolio.py", title="Portfolio"),
    st.Page("pages/3_Committee.py", title="Committee"),
    st.Page("pages/4_Ask_the_Analyst.py", title="Ask the analyst"),
]).run()
