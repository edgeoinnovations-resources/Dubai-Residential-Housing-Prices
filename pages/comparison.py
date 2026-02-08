import streamlit as st
import plotly.express as px
from utils.data import load_data
from utils.constants import PROPERTY_COLORS, PROPERTY_ORDER

st.sidebar.title("\U0001f3e0 Dubai RPPI")
st.sidebar.caption("Data: Dubai Statistics Center\nBase Year: 2019 = 100\nFrequency: Quarterly")

df_quarterly, df_annual, latest_quarter = load_data()

st.title("\U0001f3e0 Villas vs Apartments: The Great Divergence")

# Filter to Villas and Apartments only
df_va = df_quarterly[df_quarterly["property_type"].isin(["Villas", "Apartments"])].copy()

# --- Dual-line chart with gap annotation ---
fig1 = px.line(
    df_va,
    x="date",
    y="index_value",
    color="property_type",
    color_discrete_map=PROPERTY_COLORS,
    category_orders={"property_type": ["Villas", "Apartments"]},
    labels={"index_value": "Price Index", "date": "Date", "property_type": "Property Type"},
    template="plotly_white",
    custom_data=["quarter_label", "property_type"],
)

fig1.update_traces(
    hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[0]}<br>Index: %{y:.1f}<extra></extra>"
)

# COVID shaded region
fig1.add_vrect(
    x0="2020-01-01",
    x1="2021-04-01",
    fillcolor="gray",
    opacity=0.1,
    line_width=0,
    annotation_text="COVID Impact",
    annotation_position="top left",
    annotation_font_color="gray",
)

# Gap annotation at latest point
latest_date = df_va["date"].max()
villa_latest = df_va[(df_va["property_type"] == "Villas") & (df_va["date"] == latest_date)][
    "index_value"
].iloc[0]
apt_latest = df_va[(df_va["property_type"] == "Apartments") & (df_va["date"] == latest_date)][
    "index_value"
].iloc[0]
gap = villa_latest - apt_latest

fig1.add_annotation(
    x=latest_date,
    y=(villa_latest + apt_latest) / 2,
    text=f"Gap: {gap:.1f} points",
    showarrow=True,
    arrowhead=2,
    font=dict(size=13, color="#E74C3C"),
    bgcolor="white",
    bordercolor="#E74C3C",
    borderwidth=1,
)

fig1.update_layout(
    title="Price Index: Villas vs Apartments",
    yaxis_title="Index Value",
    legend_title_text="",
    height=500,
)

st.plotly_chart(fig1, use_container_width=True, key="comparison_dual_line")

# --- Indexed growth comparison ---
st.subheader("Indexed Growth (Q1 2019 = 100)")

df_indexed = df_va.copy()
for prop in ["Villas", "Apartments"]:
    mask = df_indexed["property_type"] == prop
    base_val = df_indexed.loc[mask].sort_values("date")["index_value"].iloc[0]
    df_indexed.loc[mask, "indexed"] = (df_indexed.loc[mask, "index_value"] / base_val) * 100

fig2 = px.line(
    df_indexed,
    x="date",
    y="indexed",
    color="property_type",
    color_discrete_map=PROPERTY_COLORS,
    category_orders={"property_type": ["Villas", "Apartments"]},
    labels={"indexed": "Indexed Value (Q1 2019 = 100)", "date": "Date", "property_type": ""},
    template="plotly_white",
    custom_data=["quarter_label", "property_type"],
)

fig2.update_traces(
    hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[0]}<br>Indexed: %{y:.1f}<extra></extra>"
)

fig2.add_hline(y=100, line_dash="dash", line_color="gray")

fig2.update_layout(
    title="Relative Growth from Q1 2019 Baseline",
    yaxis_title="Indexed Value",
    legend_title_text="",
    height=450,
)

st.plotly_chart(fig2, use_container_width=True, key="comparison_indexed")

# --- Gap chart (Villa premium) ---
st.subheader("Villa Premium Over Apartments (Index Points)")

df_pivot = df_va.pivot_table(
    index=["date", "quarter_label"], columns="property_type", values="index_value"
).reset_index()
df_pivot["gap"] = df_pivot["Villas"] - df_pivot["Apartments"]

fig3 = px.area(
    df_pivot,
    x="date",
    y="gap",
    labels={"gap": "Gap (Index Points)", "date": "Date"},
    template="plotly_white",
    color_discrete_sequence=["#E74C3C"],
    custom_data=["quarter_label"],
)

fig3.update_traces(
    hovertemplate="%{customdata[0]}<br>Gap: %{y:.1f} points<extra></extra>"
)

fig3.add_hline(y=0, line_dash="solid", line_color="black")

fig3.update_layout(
    title="Villa\u2013Apartment Index Gap Over Time",
    yaxis_title="Gap (Index Points)",
    height=400,
)

st.plotly_chart(fig3, use_container_width=True, key="comparison_gap")

# --- Key stat callout ---
# Compute total appreciation from Q1 2019 to Q4 2024
first_date = df_va["date"].min()
villa_first = df_va[(df_va["property_type"] == "Villas") & (df_va["date"] == first_date)][
    "index_value"
].iloc[0]
apt_first = df_va[(df_va["property_type"] == "Apartments") & (df_va["date"] == first_date)][
    "index_value"
].iloc[0]

villa_appreciation = ((villa_latest / villa_first) - 1) * 100
apt_appreciation = ((apt_latest / apt_first) - 1) * 100

col_l, col_r = st.columns(2)
with col_l:
    st.metric(
        "Villas: Total Appreciation",
        f"+{villa_appreciation:.1f}%",
        help="Q1 2019 to Q4 2024",
    )
with col_r:
    st.metric(
        "Apartments: Total Appreciation",
        f"+{apt_appreciation:.1f}%",
        help="Q1 2019 to Q4 2024",
    )
