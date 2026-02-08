import pandas as pd
import streamlit as st
from pathlib import Path
from utils.constants import ARABIC_TO_ENGLISH, QUARTER_LABELS


@st.cache_data
def load_data():
    csv_path = Path(__file__).parent.parent / "Residential_Property_Index_2025-06-23_08-58-30.csv"
    df = pd.read_csv(csv_path)

    # Strip whitespace from all string columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype(str).str.strip()

    # Map Arabic property names to English
    df["property_type"] = df["residential_properties"].map(ARABIC_TO_ENGLISH)
    df.drop(columns=["residential_properties"], inplace=True)

    # Rename index column for readability
    df.rename(columns={"residential_property_price_index": "index_value"}, inplace=True)

    # Parse numeric columns
    df["index_value"] = pd.to_numeric(df["index_value"], errors="coerce")
    df["weight"] = pd.to_numeric(df["weight"], errors="coerce")

    # Handle "null" strings in quarter and change columns
    df["quarter"] = df["quarter"].replace("null", pd.NA)
    df["quarterly_change"] = df["quarterly_change"].replace("null", pd.NA)
    df["annual_change"] = df["annual_change"].replace("null", pd.NA)

    # Convert quarter to integer where not null
    df["quarter"] = pd.to_numeric(df["quarter"], errors="coerce")
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype(int)

    # Convert change columns to percentages
    df["quarterly_change"] = pd.to_numeric(df["quarterly_change"], errors="coerce")
    df["annual_change"] = pd.to_numeric(df["annual_change"], errors="coerce")
    df["qoq_pct"] = df["quarterly_change"] * 100
    df["yoy_pct"] = df["annual_change"] * 100

    # Separate quarterly and annual DataFrames
    df_quarterly = df[df["quarter"].notna()].copy()
    df_annual = df[df["quarter"].isna()].copy()

    # Create proper date column for quarterly data
    quarter_to_month = {1: 1, 2: 4, 3: 7, 4: 10}
    df_quarterly["quarter"] = df_quarterly["quarter"].astype(int)
    df_quarterly["date"] = pd.to_datetime(
        df_quarterly.apply(
            lambda r: f"{int(r['year'])}-{quarter_to_month[int(r['quarter'])]:02d}-01", axis=1
        )
    )

    # Quarter label
    df_quarterly["quarter_label"] = (
        df_quarterly["quarter"].map(QUARTER_LABELS) + " " + df_quarterly["year"].astype(str)
    )

    # Cumulative growth from base (Q1 2019)
    for prop in df_quarterly["property_type"].unique():
        mask = df_quarterly["property_type"] == prop
        base = df_quarterly.loc[mask].sort_values("date")["index_value"].iloc[0]
        df_quarterly.loc[mask, "cumulative_growth"] = (
            (df_quarterly.loc[mask, "index_value"] / base) - 1
        ) * 100

    # Weighted contributions
    villas_mask = df_quarterly["property_type"] == "Villas"
    apts_mask = df_quarterly["property_type"] == "Apartments"
    df_quarterly.loc[villas_mask, "weighted_contribution"] = (
        0.260130156 * df_quarterly.loc[villas_mask, "index_value"]
    )
    df_quarterly.loc[apts_mask, "weighted_contribution"] = (
        0.739869844 * df_quarterly.loc[apts_mask, "index_value"]
    )

    # Sort
    df_quarterly.sort_values(["date", "property_type"], inplace=True)
    df_quarterly.reset_index(drop=True, inplace=True)
    df_annual.sort_values(["year", "property_type"], inplace=True)
    df_annual.reset_index(drop=True, inplace=True)

    # Build latest_quarter dict
    latest_date = df_quarterly["date"].max()
    latest_rows = df_quarterly[df_quarterly["date"] == latest_date]
    latest_quarter = {}
    for _, row in latest_rows.iterrows():
        latest_quarter[row["property_type"]] = {
            "index_value": row["index_value"],
            "qoq_pct": row["qoq_pct"],
            "yoy_pct": row["yoy_pct"],
            "quarter_label": row["quarter_label"],
        }

    return df_quarterly, df_annual, latest_quarter
