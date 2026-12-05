import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1.0]

    # Filter households whose "How much money has the household paid in the last 12 months" is "Value"
    df_crh_filtered = df_crh[df_crh["crh03_1"] == 1.0]

    # Compute average "Value money paid in pesos last 12 months" (ignoring missing values)
    avg_crh03_2 = df_crh_filtered["crh03_2"].dropna().mean()

    # Filter households whose "Value money paid in pesos last 12 months" is greater than the average
    df_crh_filtered = df_crh_filtered[(df_crh_filtered["crh03_2"] > avg_crh03_2) & (~df_crh_filtered["crh03_2"].isna())]

    # Merge the two filtered DataFrames on "Household ID"
    df_merged = pd.merge(df_nna_filtered, df_crh_filtered, on="folio")

    # Select the required columns
    df_result = df_merged[["folio", "crh03_2"]]

    return df_result