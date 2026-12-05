import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes" and whose "Age Interviewed" is at least 18
    filtered_df = df_portad[(df_portad["nna01"] == 1) & (df_portad["edad"] >= 18)]

    # Merge the filtered households with the "ii_in" table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    avg_age_by_state = merged_df.groupby("ent")["edad"].mean().reset_index()

    return avg_age_by_state