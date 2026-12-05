import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" is "Very safe"
    safe_households = df_vlh[df_vlh["vlh04"] == 1]["folio"]

    # Merge with portad to get age information
    merged_df = df_portad[df_portad["folio"].isin(safe_households)]

    # Group by state and calculate average age
    result = merged_df.groupby("ent")["edad"].mean().reset_index()
    result.columns = ["state", "average_age"]

    return result