import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]

    # Filter households for which the answer to "Feel safe at home?" is "Very safe"
    safe_households = df_vlh[(df_vlh["vlh04"] == 1)]

    # Merge safe households with ii_portad and ii_in tables
    merged_df = pd.merge(safe_households, df_portad, on="folio")
    merged_df = pd.merge(merged_df, df_in, on="folio")

    # Group by "State" and calculate average "Age Interviewed"
    avg_age_by_state = merged_df.groupby("ent")["edad"].mean().reset_index()

    return avg_age_by_state