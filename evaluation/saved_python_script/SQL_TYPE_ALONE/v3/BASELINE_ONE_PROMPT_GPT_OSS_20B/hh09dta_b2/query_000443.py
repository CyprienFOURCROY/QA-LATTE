import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"][["folio", "ls", "ah03d"]].rename(columns={"ls": "ls_ah"})
    
    # Merge household-level tables
    df = df_portad.merge(df_crh, on="folio", how="inner")
    df = df.merge(df_ah, on="folio", how="inner")
    
    # Apply filters
    df_filtered = df[
        (df["ls"] == "01") &
        (df["ls_ah"] == 1.0) &
        (df["crh02_1"] == 1.0) &
        (df["crh04_1"] == 1.0) &
        (df["ah03d"] == 1.0)
    ]
    
    # Group by state and compute average and count
    result = (
        df_filtered
        .groupby("ent")["crh04_2"]
        .agg(average_value_pesos_total_debts_interests="mean", count="count")
        .reset_index()
    )
    
    # Keep only states with at least 5 households
    result = result[result["count"] >= 5]
    
    # Sort by average descending
    result = result.sort_values("average_value_pesos_total_debts_interests", ascending=False)
    
    # Return only required columns
    return result[["ent", "average_value_pesos_total_debts_interests"]]