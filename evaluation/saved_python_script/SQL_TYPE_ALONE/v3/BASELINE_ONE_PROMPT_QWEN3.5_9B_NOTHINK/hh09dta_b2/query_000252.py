import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Map state code to name
    state_map = {
        20: "Oaxaca"
    }

    # Filter for Oaxaca
    df_oaxaca = df_portad[df_portad["ent"] == 20].copy()

    # Merge with credit data
    df_merged = df_oaxaca.merge(df_crh, on="folio", how="inner")

    # Filter for "Last 12 months money owed credit/loans" == "Value" (crh02_1 == 1)
    # Ignore missing values in crh02_1
    df_valid_debt = df_merged[df_merged["crh02_1"] == 1].copy()

    # Calculate average of "Last 12 months money value in pesos owed credit/loans" (crh02_2)
    # over all households where crh02_1 == 1, ignoring NaNs
    avg_debt = df_valid_debt["crh02_2"].mean()

    # Filter for debt value > average
    result = df_valid_debt[df_valid_debt["crh02_2"] > avg_debt]

    # Select required columns
    result = result[["folio", "ent", "crh02_2"]]
    result.columns = ["Household ID", "State", "Last 12 months money value in pesos owed credit/loans"]

    return result