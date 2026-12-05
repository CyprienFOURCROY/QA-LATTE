import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    # Compute average age across all households
    avg_age_all = df_portad["edad"].mean()
    # Merge on folio
    merged = df_portad.merge(df_vlh[["folio", "vlh08a"]], on="folio", how="inner")
    # Filter households with Yes (1) and age greater than average
    filtered = merged[(merged["vlh08a"] == 1) & (merged["edad"] > avg_age_all)]
    # Compute results
    total_households = filtered.shape[0]
    average_age = filtered["edad"].mean()
    return pd.DataFrame(
        {"total_households": [total_households], "average_age": [average_age]}
    )