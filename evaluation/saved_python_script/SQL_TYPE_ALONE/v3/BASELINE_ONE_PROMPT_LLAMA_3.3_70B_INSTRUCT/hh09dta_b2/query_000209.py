import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where "HHM owns motor vehicle?" is "Yes"
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1.0]

    # Merge df_ah_filtered with df_portad on "folio"
    df_merged = pd.merge(df_ah_filtered, df_portad, on="folio")

    # Group by "ent" (State) and calculate average "ah04a_2" (Value living house)
    df_grouped = df_merged.groupby("ent")["ah04a_2"].mean().reset_index()

    # Drop rows with missing values
    df_grouped = df_grouped.dropna()

    # Sort by average "ah04a_2" in descending order and select top 5
    df_top_5 = df_grouped.sort_values(by="ah04a_2", ascending=False).head(5)

    return df_top_5