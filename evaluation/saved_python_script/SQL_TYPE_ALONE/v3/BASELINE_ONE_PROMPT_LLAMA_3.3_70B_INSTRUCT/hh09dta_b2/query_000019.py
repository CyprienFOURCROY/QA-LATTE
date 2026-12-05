import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where "HHM owns electronic device?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03e"] == 1.0]

    # Merge df_ah_filtered with df_portad on "folio"
    df_merged = pd.merge(df_ah_filtered, df_portad, on="folio")

    # Replace missing values in "ah04e_2" with 0
    df_merged["ah04e_2"] = df_merged["ah04e_2"].fillna(0)

    # Group by "ent" and calculate average "ah04e_2"
    df_grouped = df_merged.groupby("ent")["ah04e_2"].mean().reset_index()

    # Sort by average "ah04e_2" in descending order and get top 10
    df_top_10 = df_grouped.sort_values("ah04e_2", ascending=False).head(10)

    return df_top_10