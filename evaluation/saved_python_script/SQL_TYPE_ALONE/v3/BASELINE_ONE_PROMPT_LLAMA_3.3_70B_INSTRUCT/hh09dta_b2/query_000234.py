import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where "HHM owns living house?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03a"] == 1.0]

    # Merge with portad table
    df_merged = pd.merge(df_ah_filtered, df_portad, on="folio")

    # Fill missing values with 0
    df_merged["ah04a_2"] = df_merged["ah04a_2"].fillna(0)

    # Group by "State" and calculate average "Value living house"
    df_grouped = df_merged.groupby("ent")["ah04a_2"].mean().reset_index()

    # Sort by average "Value living house" in descending order and get top 5
    df_sorted = df_grouped.sort_values(by="ah04a_2", ascending=False).head(5)

    return df_sorted