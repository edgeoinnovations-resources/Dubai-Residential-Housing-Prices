import streamlit as st

st.set_page_config(
    page_title="Dubai Property Index",
    page_icon="\U0001f3e0",
    layout="wide",
    initial_sidebar_state="expanded",
)

overview = st.Page("pages/overview.py", title="Overview", icon="\U0001f4c8", default=True)
comparison = st.Page("pages/comparison.py", title="Villas vs Apartments", icon="\U0001f3e0")
growth = st.Page("pages/growth_rates.py", title="Growth Rates", icon="\U0001f4ca")
structure = st.Page("pages/market_structure.py", title="Market Structure", icon="\u2696\ufe0f")

pg = st.navigation([overview, comparison, growth, structure])
pg.run()
