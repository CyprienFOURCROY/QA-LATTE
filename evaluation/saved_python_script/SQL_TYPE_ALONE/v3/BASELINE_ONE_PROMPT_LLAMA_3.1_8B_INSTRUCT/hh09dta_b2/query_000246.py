import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "Last 5 years HH: unemployment/failure com HHM" is "Yes" and whose "Which type of institution HHM have savings: Do not have savings" is "Do not have savings"
    filtered_df = df_portad.merge(df_crh, on="folio")
    filtered_df = filtered_df[(filtered_df["se01c"] == 1) & (filtered_df["crh01_1a"] == 1)]

    # Group by "State" and calculate the average "Age Interviewed" for each group
    grouped_df = filtered_df.groupby("ent")["edad"].mean().reset_index()

    # Filter groups with at least 50 households
    filtered_groups = grouped_df[grouped_df["edad"] >= 50]

    # Sort the groups by average "Age Interviewed" in descending order and select the top 5 groups
    top_groups = filtered_groups.nlargest(5, "edad")

    # Return the top 5 groups as a DataFrame
    return top_groups