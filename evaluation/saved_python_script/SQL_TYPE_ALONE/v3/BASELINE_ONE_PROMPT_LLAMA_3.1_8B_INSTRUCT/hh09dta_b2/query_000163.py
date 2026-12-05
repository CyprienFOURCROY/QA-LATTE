import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_su = tables["ii_su"]

    # Filter households for which the answer to "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes" and whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    filtered_df = df_portad.merge(df_vlh, on="folio")
    filtered_df = filtered_df.merge(df_su, on="folio")
    filtered_df = filtered_df[(filtered_df["vlh08a"] == 1) & (filtered_df["su01"] == 1)]

    # Group by "State" and calculate average "Age Interviewed"
    grouped_df = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Sort by average "Age Interviewed" in descending order and select the top 3 values
    sorted_df = grouped_df.sort_values(by="edad", ascending=False).head(3)

    return sorted_df