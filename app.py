import streamlit as st

AI_DISCLOSURE = "AI use: I used OpenAI Codex to build, test and document this system and Claude (Anthropic) to plan the design and write my Codex prompts. Purdue GenAI Studio (model: gpt-oss:120b) reads Costco's FY2026 10-K MD&A to find evidence on gross-margin drivers; a deterministic guard verifies every quote and number before use, and an 'Ask the analyst' chatbot answers committee questions only from the system's own outputs; a guard blocks any number it cannot trace. The analysis and the decision are mine. Education, not investment advice."

st.set_page_config(page_title="Integrated Financial Analysis System")
st.caption(AI_DISCLOSURE)
st.navigation([
    st.Page("pages/1_Valuation.py", title="Valuation"),
    st.Page("pages/2_Portfolio.py", title="Portfolio"),
    st.Page("pages/3_Committee.py", title="Committee"),
    st.Page("pages/4_Ask_the_Analyst.py", title="Ask the analyst"),
]).run()
