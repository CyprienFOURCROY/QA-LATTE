import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_nna"]  # Corrected table name

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_in[df_in["nna01"] == 1]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    avg_age_by_state = merged_df.groupby("ent")["edad"].mean().reset_index()

    return avg_age_by_state