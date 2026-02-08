import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data import load_data
from utils.constants import PROPERTY_COLORS, PROPERTY_ORDER, QUARTER_LABELS

st.sidebar.title("\U0001f3e0 Dubai RPPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2019 = 100\nFrequency: Quarterly")

df_quarterly, df_annual, latest_quarter = load_data()

st.title("\U0001f4ca Growth Rate Analysis")

# Sidebar controls
change_type = st.sidebar.radio(
    "Change Metric",
    ["Quarter-over-Quarter", "Year-over-Year"],
    key="growth_change_type",
)

selected_types = st.sidebar.multiselect(
    "Property Types",
    PROPERTY_ORDER,
    default=PROPERTY_ORDER,
    key="growth_property_types",
)

if not selected_types:
    st.warning("Please select at least one property type.")
    st.stop()

col_name = "qoq_pct" if change_type == "Quarter-over-Quarter" else "yoy_pct"
col_label = "QoQ Change (%)" if col_name == "qoq_pct" else "YoY Change (%)"

df_filtered = df_quarterly[df_quarterly["property_type"].isin(selected_types)].copy()
df_chart = df_filtered.dropna(subset=[col_name])

# --- Growth rate line chart ---
fig1 = px.line(
    df_chart,
    x="date",
    y=col_name,
    color="property_type",
    color_discrete_map=PROPERTY_COLORS,
    category_orders={"property_type": PROPERTY_ORDER},
    markers=True,
    labels={col_name: col_label, "date": "Date", "property_type": "Property Type"},
    template="plotly_white",
    custom_data=["quarter_label", "property_type"],
)

fig1.update_traces(
    hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[0]}<br>%{y:+.1f}%<extra></extra>"
)

fig1.add_hline(y=0, line_dash="solid", line_color="black")

fig1.update_layout(
    title=f"{change_type} Growth Rate",
    yaxis_title=col_label,
    yaxis_ticksuffix="%",
    legend_title_text="",
    height=500,
)

st.plotly_chart(fig1, use_container_width=True, key="growth_line_chart")

# --- Bar chart: latest year quarterly breakdown ---
st.subheader("2024 Quarterly Growth (QoQ %)")

df_2024 = df_filtered[df_filtered["year"] == 2024].dropna(subset=["qoq_pct"]).copy()
df_2024["quarter_str"] = df_2024["quarter"].map(QUARTER_LABELS)

fig2 = px.bar(
    df_2024,
    x="quarter_str",
    y="qoq_pct",
    color="property_type",
    barmode="group",
    color_discrete_map=PROPERTY_COLORS,
    category_orders={"property_type": PROPERTY_ORDER, "quarter_str": ["Q1", "Q2", "Q3", "Q4"]},
    labels={"qoq_pct": "QoQ Change (%)", "quarter_str": "Quarter", "property_type": ""},
    template="plotly_white",
    text_auto=".1f",
)

fig2.update_layout(
    yaxis_ticksuffix="%",
    yaxis_title="QoQ Change (%)",
    height=400,
)

st.plotly_chart(fig2, use_container_width=True, key="growth_bar_2024")

# --- Heatmap per property type ---
st.subheader("Year-over-Year Growth Heatmap")

tabs = st.tabs(PROPERTY_ORDER)

for tab, prop in zip(tabs, PROPERTY_ORDER):
    with tab:
        df_prop = df_quarterly[df_quarterly["property_type"] == prop].dropna(subset=["yoy_pct"])
        heat_data = df_prop.pivot_table(index="year", columns="quarter", values="yoy_pct")
        heat_data.columns = [QUARTER_LABELS[int(c)] for c in heat_data.columns]
        heat_data = heat_data.sort_index(ascending=True)

        fig_heat = px.imshow(
            heat_data,
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            text_auto=".1f",
            labels={"x": "Quarter", "y": "Year", "color": "YoY %"},
            aspect="auto",
        )

        fig_heat.update_layout(
            title=f"{prop} \u2014 YoY Change (%)",
            height=350,
        )

        st.plotly_chart(fig_heat, use_container_width=True, key=f"heatmap_{prop}")

# --- Summary table ---
st.subheader("Annual Summary")

df_table = df_annual[["year", "property_type", "index_value", "yoy_pct"]].copy()
df_table = df_table.sort_values(["year", "property_type"]).reset_index(drop=True)
df_table.columns = ["Year", "Property Type", "Annual Index", "Annual Change (%)"]

st.dataframe(
    df_table.style.format({"Annual Index": "{:.1f}", "Annual Change (%)": "{:+.1f}%"}).map(
        lambda v: "color: #27ae60" if isinstance(v, (int, float)) and v > 0 else (
            "color: #e74c3c" if isinstance(v, (int, float)) and v < 0 else ""
        ),
        subset=["Annual Change (%)"],
    ),
    use_container_width=True,
    hide_index=True,
    key="growth_summary_table",
)
