import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_crh[(df_crh["crh02_1"] == 1) & (~df_crh["crh02_1"].isna())]

    # Filter out rows with missing values in "crh02_2"
    df_filtered = df_filtered.dropna(subset=["crh02_2"])

    # Compute the average "Last 12 months money value in pesos owed credit/loans"
    avg_crh02_2 = df_filtered["crh02_2"].mean()

    # Filter households whose "Last 12 months money value in pesos owed credit/loans" is greater than the average
    df_top_10 = df_filtered[df_filtered["crh02_2"] > avg_crh02_2].nlargest(10, "crh02_2")

    # Select the required columns
    df_result = df_top_10[["folio", "ent", "crh02_2"]]

    # Merge with ii_portad to get the required columns
    df_result = pd.merge(df_result, df_portad, on="folio")

    return df_result