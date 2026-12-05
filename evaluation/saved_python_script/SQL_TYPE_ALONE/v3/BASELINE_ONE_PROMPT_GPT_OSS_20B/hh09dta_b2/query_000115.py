import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]
    
    # Aggregate household-level data from ii_ah
    df_ah_house = (
        df_ah.groupby("folio")
        .agg(ah03e=("ah03e", "first"), ah04e_2=("ah04e_2", "first"))
        .reset_index()
    )
    
    # Merge with ii_su on folio
    df_merged = pd.merge(df_su, df_ah_house, on="folio", how="inner")
    
    # Filter households where su01 == 1 (Yes) and ah03e == 1 (Yes)
    df_filtered = df_merged[(df_merged["su01"] == 1) & (df_merged["ah03e"] == 1)]
    
    # Drop households with missing Parcels/Owned Land (su021)
    df_filtered = df_filtered.dropna(subset=["su021"])
    
    # Treat missing Value electronic device (ah04e_2) as 0
    df_filtered = df_filtered.copy()
    df_filtered["ah04e_2"] = df_filtered["ah04e_2"].fillna(0)
    
    # Group by Parcels/Owned Land (su021) and compute required aggregates
    grouped = (
        df_filtered.groupby("su021")
        .agg(
            avg_value_electronic_device=("ah04e_2", "mean"),
            avg_total_plots=("su03", "mean"),
            household_count=("su021", "count")
        )
        .reset_index()
    )
    
    # Sort by average Value electronic device descending and take top 5
    result = grouped.sort_values("avg_value_electronic_device", ascending=False).head(5)
    
    # Rename su021 column to match the requested name
    result = result.rename(columns={"su021": "Parcels/Owned Land"})
    
    return result