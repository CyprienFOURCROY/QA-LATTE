import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Merge crh and vlh on folio
    merged = pd.merge(df_crh, df_vlh, on="folio", how="inner")

    # Filter for unsafe or very unsafe (3 or 4)
    unsafe_vlh = merged[merged["vlh04"].isin([3.0, 4.0])]

    # Calculate average of crh03_2 (Last 12 months money value in pesos owed credit/loans)
    avg_loan = unsafe_vlh["crh03_2"].mean()

    # Filter households with crh03_2 > average
    high_debt = merged[merged["crh03_2"] > avg_loan]

    # Select required columns
    result = high_debt[["folio", "crh03_2", "vlh04"]].rename(
        columns={"folio": "Household ID", "crh03_2": "Last 12 months money value in pesos owed credit/loans", "vlh04": "Feel safe at home?"}
    )

    return result