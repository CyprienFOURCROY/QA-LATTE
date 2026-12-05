import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    # Filter households in Oaxaca with age > 30
    df_portad_filtered = df_portad[(df_portad["ent"] == 20) & (df_portad["edad"] > 30)]
    # Merge with credit data on household ID
    df_merged = pd.merge(df_portad_filtered, df_crh, on="folio", how="inner")
    # Keep only rows where total debts + interests is a value
    df_merged = df_merged[df_merged["crh04_1"] == 1]
    # Compute average of total debts + interests
    avg_debts = df_merged["crh04_2"].mean()
    # Filter households with debts > average
    df_filtered = df_merged[df_merged["crh04_2"] > avg_debts]
    # Remove duplicate households
    df_filtered = df_filtered.drop_duplicates(subset="folio", keep="first")
    # Prepare output
    result = df_filtered[["folio", "edad", "ent", "crh04_2"]].rename(
        columns={
            "folio": "Household ID",
            "edad": "Age Interviewed",
            "ent": "State",
            "crh04_2": "Value pesos total debts + interests",
        }
    )
    return result