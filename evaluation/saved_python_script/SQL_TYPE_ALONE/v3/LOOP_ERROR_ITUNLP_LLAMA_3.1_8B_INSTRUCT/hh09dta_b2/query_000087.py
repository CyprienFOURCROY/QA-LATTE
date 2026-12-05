import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Compute average age
    avg_age = df_portad["edad"].mean()

    # Filter households with age greater than average age and HHM owns/shares non-ag business is "Yes"
    filtered_df = df_portad[(df_portad["edad"] > avg_age) & (df_portad["rel"] == 1) & (df_nna["nna01"] == 1)]

    # Merge filtered households with ii_in table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Compute average "Last 12 months number non-ag business owned/shared"
    avg_nna02 = merged_df["in02k"].mean()

    return pd.DataFrame({"average_nna02": [avg_nna02]})