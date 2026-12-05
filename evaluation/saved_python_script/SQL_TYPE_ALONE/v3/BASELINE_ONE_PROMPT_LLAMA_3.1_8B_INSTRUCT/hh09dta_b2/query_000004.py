import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes"
    df_filtered = df_in[df_in["inr02a"] == 1]

    # Merge with ii_portad to get the "State" column
    df_merged = pd.merge(df_filtered, df_portad, on="folio")

    # Group by "State" and count the number of households
    df_grouped = df_merged.groupby("ent").size().reset_index(name="count")

    # Get the "State" with the highest number of households
    max_state = df_grouped.loc[df_grouped["count"].idxmax()]["ent"]

    # Get the number of households for the "State" with the highest number
    max_count = df_grouped.loc[df_grouped["count"].idxmax()]["count"]

    # Return a DataFrame with the result
    return pd.DataFrame({"max_state": [max_state], "max_count": [max_count]})