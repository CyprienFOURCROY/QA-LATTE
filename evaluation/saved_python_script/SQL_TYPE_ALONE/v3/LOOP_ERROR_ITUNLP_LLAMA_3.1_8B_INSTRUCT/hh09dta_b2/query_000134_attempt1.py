import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_filtered = df_crh[df_crh["crh02_1"] == 1]

    # Merge with ii_ah to get the "State" column
    df_merged = pd.merge(df_filtered, df_ah, on="folio")

    # Replace missing values with 0
    df_merged["crh02_2"] = df_merged["crh02_2"].fillna(0)

    # Group by "State" and find the maximum of "Last 12 months money value in pesos owed credit/loans"
    df_max = df_merged.groupby("ent")["crh02_2"].max().reset_index()

    # Sort by maximum value in descending order and select the top 5
    df_sorted = df_max.sort_values("crh02_2", ascending=False).head(5)

    return df_sorted