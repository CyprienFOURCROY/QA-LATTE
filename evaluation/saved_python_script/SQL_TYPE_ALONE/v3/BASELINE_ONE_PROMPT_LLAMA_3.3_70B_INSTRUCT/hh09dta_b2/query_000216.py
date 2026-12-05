import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households where "HHM owns living house?" is "No"
    df_ah_filtered = df_ah[df_ah["ah03a"] == 3.0]

    # Merge with ii_portad to get "State"
    df_merged = pd.merge(df_ah_filtered, df_portad, on="folio")

    # Group by "State" and calculate average "Value electronic device"
    df_grouped = df_merged.groupby("ent")["ah04e_2"].mean().reset_index()

    # Filter averages greater than 500
    df_filtered = df_grouped[df_grouped["ah04e_2"] > 500]

    # Sort by average "Value electronic device" in descending order
    df_sorted = df_filtered.sort_values(by="ah04e_2", ascending=False)

    return df_sorted