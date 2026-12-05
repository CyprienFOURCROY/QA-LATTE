import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    # Select households with "Last 12 months money owed credit/loans" as "Value"
    df_filtered = df_crh[df_crh["crh02_1"] == 1]
    # Compute average of "Last 12 months money value in pesos owed credit/loans"
    avg_value = df_filtered["crh02_2"].mean()
    # Keep those with value greater than the average
    df_filtered = df_filtered[df_filtered["crh02_2"] > avg_value]
    # Get top 10 by value descending
    df_top = df_filtered.sort_values("crh02_2", ascending=False).head(10)
    # Merge with state information
    df_result = df_top.merge(df_portad[["folio", "ent"]], on="folio", how="left")
    # Rename columns to requested names
    df_result = df_result.rename(columns={
        "folio": "Household ID",
        "ent": "State",
        "crh02_2": "Last 12 months money value in pesos owed credit/loans"
    })
    # Return only the required columns
    return df_result[["Household ID", "State", "Last 12 months money value in pesos owed credit/loans"]]