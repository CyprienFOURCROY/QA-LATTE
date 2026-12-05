import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Filter households for which the answer to "HHM owns motor vehicle?" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_ah[(df_ah["ah03d"] == 1) & (df_ah["crh02_1"] == 1)]

    # Merge the filtered households with the portad table to get the "State" and "Age Interviewed" columns
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group the merged dataframe by "State" and calculate the average "Age Interviewed" for each group
    grouped_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Filter the grouped dataframe to only include those whose average "Age Interviewed" is greater than 30
    filtered_grouped_df = grouped_df[grouped_df["edad"] > 30]

    return filtered_grouped_df