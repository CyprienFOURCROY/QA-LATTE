import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Calculate the average age interviewed
    avg_age = df_portad["edad"].mean()

    # Filter households where age is greater than the average age and they own/share non-ag business
    filtered_df = df_portad.merge(df_nna, on="folio")
    filtered_df = filtered_df[(filtered_df["edad"] > avg_age) & (filtered_df["nna01"] == 1)]

    # Calculate the average number of non-ag businesses owned/shared
    avg_non_ag_businesses = filtered_df["nna02"].mean()

    return pd.DataFrame({"average_non_ag_businesses": [avg_non_ag_businesses]})