import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    # Filter households that answered "Yes" to Other Government Help
    mask = df_in["in03c_1"] == 1
    df_filtered = df_in.loc[mask, ["folio"]]
    # Merge with credit data to get debt values
    df_merged = df_filtered.merge(df_crh[["folio", "crh04_2"]], on="folio", how="inner")
    # Compute average, ignoring NaNs
    avg_value = df_merged["crh04_2"].mean()
    return pd.DataFrame({"average_value_pesos_total_debts_interests": [avg_value]})