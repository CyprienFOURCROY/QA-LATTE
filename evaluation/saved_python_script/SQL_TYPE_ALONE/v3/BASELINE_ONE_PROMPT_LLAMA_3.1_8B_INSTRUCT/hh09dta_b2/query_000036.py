import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households whose "Amount received directly Other Government Program" is greater than 0
    filtered_df = df_in[df_in["in02a10_1"] == 1]

    # Merge with ii_portad to get "Age Interviewed"
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Filter households where "State" is not NaN
    filtered_merged_df = merged_df[merged_df["ent"].notna()]

    # Group by "State" and calculate average "Age Interviewed"
    grouped_df = filtered_merged_df.groupby("ent")["edad"].mean().reset_index()

    # Filter households where average "Age Interviewed" is greater than 35
    filtered_grouped_df = grouped_df[grouped_df["edad"] > 35]

    # Sort by average "Age Interviewed" in descending order and select top 5
    sorted_df = filtered_grouped_df.sort_values(by="edad", ascending=False).head(5)

    # Return the result
    return sorted_df