import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Merge tables on 'folio'
    merged = pd.merge(df_portad, df_crh, on="folio", how="inner")
    merged = pd.merge(merged, df_nna, on="folio", how="inner")

    # Filter households where:
    # 1. "Feel safe at home?" is "Unsafe" or "Very unsafe" (vlh04 == 3 or 4)
    # 2. "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # 3. "How much money has the household paid in the last 12 months" is "Value" (crh03_1 == 1)
    filtered = merged[
        ((merged["vlh04"] == 3) | (merged["vlh04"] == 4)) &
        (merged["nna01"] == 1) &
        (merged["crh03_1"] == 1)
    ]

    # Group by 'ent' (State) and calculate the average of 'crh03_2' (Value money paid in pesos last 12 months)
    # Ignore missing values (NaN)
    grouped = filtered.groupby("ent")["crh03_2"].mean().reset_index()

    # Sort by average value in descending order and take top 5
    top5 = grouped.sort_values("crh03_2", ascending=False).head(5)

    # Rename columns for clarity
    result = top5.rename(columns={"ent": "state", "crh03_2": "average_value"})

    return result