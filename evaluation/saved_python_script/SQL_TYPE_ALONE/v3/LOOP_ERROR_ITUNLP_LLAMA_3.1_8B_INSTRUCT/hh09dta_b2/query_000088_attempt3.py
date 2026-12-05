import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households whose "Age Interviewed" is at least 25 and for which the answer to "HHM owns motor vehicle?" is "Yes" and whose "Last 12 months money owed credit/loans" is "Value"
    filtered_df = df_portad[(df_portad["edad"] >= 25) & (df_ah["ah03d"] == 1) & (df_crh["crh02_1"] == 1)]

    # Merge the filtered households with the "ii_in" table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Merge the merged households with the "ii_crh" table
    merged_df = pd.merge(merged_df, df_crh, on="folio")

    # Group the merged households by "State" and calculate the average "Last 12 months money value in pesos owed credit/loans" for each group
    grouped_df = merged_df.groupby("ent")["crh02_2"].mean().reset_index()

    # Filter the groups to only include those with at least 5 households
    filtered_groups = grouped_df[grouped_df["crh02_2"].notna()].groupby("ent").filter(lambda x: len(x) >= 5)

    # Sort the filtered groups by the average "Last 12 months money value in pesos owed credit/loans" in descending order
    sorted_groups = filtered_groups.sort_values("crh02_2", ascending=False)

    # Select the top 5 groups
    top_groups = sorted_groups.head(5)

    # Return the top 5 groups as a DataFrame
    return top_groups