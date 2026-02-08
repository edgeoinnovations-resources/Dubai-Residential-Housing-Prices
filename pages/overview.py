import streamlit as st
import plotly.express as px
from utils.data import load_data
from utils.constants import PROPERTY_COLORS, PROPERTY_ORDER

st.sidebar.title("\U0001f3e0 Dubai RPPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2019 = 100\nFrequency: Quarterly")

df_quarterly, df_annual, latest_quarter = load_data()

st.title("\U0001f3e0 Dubai Residential Property Price Index")

# Metrics row
col1, col2, col3 = st.columns(3)

for col, prop in zip([col1, col2, col3], PROPERTY_ORDER):
    data = latest_quarter[prop]
    with col:
        st.metric(
            label=f"{prop} ({data['quarter_label']})",
            value=f"{data['index_value']:.1f}",
            delta=f"{data['qoq_pct']:+.1f}% QoQ",
        )

# Main line chart
fig = px.line(
    df_quarterly,
    x="date",
    y="index_value",
    color="property_type",
    color_discrete_map=PROPERTY_COLORS,
    category_orders={"property_type": PROPERTY_ORDER},
    labels={"index_value": "Price Index", "date": "Date", "property_type": "Property Type"},
    template="plotly_white",
    custom_data=["quarter_label", "property_type"],
)

fig.update_traces(
    hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[0]}<br>Index: %{y:.1f}<extra></extra>"
)

fig.add_hline(
    y=100,
    line_dash="dash",
    line_color="gray",
    annotation_text="2019 Base",
    annotation_position="bottom right",
)

fig.update_layout(
    title="Residential Property Price Index (2019\u20132024)",
    xaxis=dict(rangeslider=dict(visible=True), title=""),
    yaxis_title="Index Value (Base 2019 = 100)",
    legend_title_text="",
    height=550,
)

st.plotly_chart(fig, use_container_width=True, key="overview_main_chart")

st.info(
    "**Base Year: 2019 = 100.** An index of 150 means prices are 50% above the 2019 base level. "
    "Source: Dubai Statistics Center."
)
