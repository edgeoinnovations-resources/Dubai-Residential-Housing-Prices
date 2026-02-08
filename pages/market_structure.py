import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data import load_data
from utils.constants import PROPERTY_COLORS, PROPERTY_ORDER

st.sidebar.title("\U0001f3e0 Dubai RPPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2019 = 100\nFrequency: Quarterly")

df_quarterly, df_annual, latest_quarter = load_data()

st.title("\u2696\ufe0f Market Composition & Weighted Contributions")

# --- Donut chart ---
col_donut, col_text = st.columns([1, 1])

with col_donut:
    weight_df = pd.DataFrame(
        {"Property Type": ["Apartments", "Villas"], "Weight": [73.99, 26.01]}
    )
    fig_donut = px.pie(
        weight_df,
        names="Property Type",
        values="Weight",
        hole=0.4,
        color="Property Type",
        color_discrete_map=PROPERTY_COLORS,
        template="plotly_white",
    )
    fig_donut.update_traces(textinfo="label+percent", textposition="outside")
    fig_donut.update_layout(
        title="Market Basket Weight",
        annotations=[dict(text="Market<br>Weight", x=0.5, y=0.5, font_size=14, showarrow=False)],
        showlegend=False,
        height=400,
    )
    st.plotly_chart(fig_donut, use_container_width=True, key="structure_donut")

with col_text:
    st.markdown(
        """
        ### Basket Composition

        Dubai's Residential Property Price Index is a **weighted composite**
        of two segments:

        - **Apartments** make up **74%** of the basket weight, reflecting their
          dominance in Dubai's housing stock.
        - **Villas** account for **26%**, the premium segment.

        Because Apartments dominate the weight, the composite "All Residential"
        index tracks Apartment performance more closely, even though Villas have
        outperformed dramatically since 2021.
        """
    )

# --- Weighted contribution stacked bar ---
st.subheader("Weighted Contribution to Composite Index")

df_contrib = df_quarterly[
    df_quarterly["property_type"].isin(["Villas", "Apartments"])
].copy()

fig_stack = px.bar(
    df_contrib,
    x="quarter_label",
    y="weighted_contribution",
    color="property_type",
    barmode="stack",
    color_discrete_map=PROPERTY_COLORS,
    category_orders={
        "property_type": ["Apartments", "Villas"],
        "quarter_label": df_quarterly[df_quarterly["property_type"] == "Villas"]
        .sort_values("date")["quarter_label"]
        .tolist(),
    },
    labels={
        "weighted_contribution": "Weighted Index Contribution",
        "quarter_label": "Quarter",
        "property_type": "",
    },
    template="plotly_white",
)

fig_stack.update_layout(
    title="How Each Segment Contributes to the Composite Index",
    yaxis_title="Weighted Contribution",
    xaxis_tickangle=-45,
    height=500,
)

st.plotly_chart(fig_stack, use_container_width=True, key="structure_stacked_bar")

# --- "What if" scenario ---
st.subheader('Scenario: What If Weights Were Reversed?')

df_villas_q = df_quarterly[df_quarterly["property_type"] == "Villas"][
    ["date", "quarter_label", "index_value"]
].rename(columns={"index_value": "villa_index"})
df_apts_q = df_quarterly[df_quarterly["property_type"] == "Apartments"][
    ["date", "index_value"]
].rename(columns={"index_value": "apt_index"})
df_actual_q = df_quarterly[df_quarterly["property_type"] == "All Residential"][
    ["date", "index_value"]
].rename(columns={"index_value": "actual_composite"})

df_scenario = df_villas_q.merge(df_apts_q, on="date").merge(df_actual_q, on="date")

# Hypothetical: Villas 74%, Apartments 26%
df_scenario["hypothetical_composite"] = (
    0.74 * df_scenario["villa_index"] + 0.26 * df_scenario["apt_index"]
)

df_plot = pd.melt(
    df_scenario,
    id_vars=["date", "quarter_label"],
    value_vars=["actual_composite", "hypothetical_composite"],
    var_name="Scenario",
    value_name="Index Value",
)
df_plot["Scenario"] = df_plot["Scenario"].map(
    {
        "actual_composite": "Actual (Apts 74%, Villas 26%)",
        "hypothetical_composite": "Hypothetical (Villas 74%, Apts 26%)",
    }
)

fig_scenario = px.line(
    df_plot,
    x="date",
    y="Index Value",
    color="Scenario",
    color_discrete_map={
        "Actual (Apts 74%, Villas 26%)": "#2C3E50",
        "Hypothetical (Villas 74%, Apts 26%)": "#E74C3C",
    },
    template="plotly_white",
    custom_data=["quarter_label", "Scenario"],
)

fig_scenario.update_traces(
    hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[0]}<br>Index: %{y:.1f}<extra></extra>"
)

fig_scenario.update_layout(
    title="Actual vs. Hypothetical Composite (Reversed Weights)",
    yaxis_title="Index Value",
    legend_title_text="",
    height=450,
)

st.plotly_chart(fig_scenario, use_container_width=True, key="structure_scenario")

st.caption(
    "If Dubai's market were Villa-heavy like some Gulf cities, "
    "the headline index would be significantly higher."
)

# --- Correlation scatter ---
st.subheader("Villa\u2013Apartment Correlation")

df_scatter = df_scenario.copy()
df_scatter["year"] = df_scatter["date"].dt.year.astype(str)

fig_scatter = px.scatter(
    df_scatter,
    x="villa_index",
    y="apt_index",
    color="year",
    trendline="ols",
    trendline_scope="overall",
    labels={
        "villa_index": "Villas Index",
        "apt_index": "Apartments Index",
        "year": "Year",
    },
    template="plotly_white",
    custom_data=["quarter_label"],
)

fig_scatter.update_traces(
    hovertemplate="%{customdata[0]}<br>Villas: %{x:.1f}<br>Apartments: %{y:.1f}<extra></extra>",
    selector=dict(mode="markers"),
)

fig_scatter.update_layout(
    title="Villas vs Apartments \u2014 Are They Moving Together?",
    height=500,
)

st.plotly_chart(fig_scatter, use_container_width=True, key="structure_scatter")

# Extract R-squared from trendline
try:
    results = px.get_trendline_results(fig_scatter)
    r_squared = results.iloc[0]["px_fit_results"].rsquared
    st.caption(f"OLS Trendline R\u00b2 = {r_squared:.3f}")
except Exception:
    pass
