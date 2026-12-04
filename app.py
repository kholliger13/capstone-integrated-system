import streamlit as st

AI_DISCLOSURE = "AI use: I used OpenAI Codex to build, test and document this system and Claude (Anthropic) to plan the design and write my Codex prompts. [AI component to be added.] The analysis and the decision are mine. Education, not investment advice."

st.set_page_config(page_title="Integrated Financial Analysis System")
st.caption(AI_DISCLOSURE)
st.navigation([
    st.Page("pages/1_Valuation.py", title="Valuation"),
    st.Page("pages/2_Portfolio.py", title="Portfolio"),
    st.Page("pages/3_Committee.py", title="Committee"),
]).run()
