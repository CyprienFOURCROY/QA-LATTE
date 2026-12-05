import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    # Filter households with "Total debts + interests" == "Value" (code 1)
    df_filtered = df_crh[df_crh["crh04_1"] == 1]
    # Replace missing debt values with 0
    df_filtered = df_filtered.copy()
    df_filtered["crh04_2"] = df_filtered["crh04_2"].fillna(0)
    # Join with portad to get state and age
    df_joined = df_filtered.merge(df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    # Group by state
    agg = (
        df_joined
        .groupby("ent")
        .agg(
            total_debt=pd.NamedAgg(column="crh04_2", aggfunc="sum"),
            average_age=pd.NamedAgg(column="edad", aggfunc="mean"),
            household_count=pd.NamedAgg(column="folio", aggfunc="count")
        )
        .reset_index()
    )
    # Sort by total_debt descending and take top 10
    result = agg.sort_values("total_debt", ascending=False).head(10)
    # Rename columns for clarity
    result = result.rename(columns={"ent": "State"})
    return result