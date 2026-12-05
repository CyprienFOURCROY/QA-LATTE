import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables["ii_nna"]
    df_portad = tables["ii_portad"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_nna[df_nna["nna01"] == 1]

    # Merge with ii_portad to get the "State" column
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and calculate the average "Last 12 months number non-ag business owned/shared"
    # ignoring missing values
    grouped_df = merged_df.groupby("ent")["nna02"].mean().reset_index()

    # Filter to only include states with average "Last 12 months number non-ag business owned/shared" of at least 0
    filtered_grouped_df = grouped_df[grouped_df["nna02"] >= 0]

    # Sort by average "Last 12 months number non-ag business owned/shared" in descending order
    sorted_df = filtered_grouped_df.sort_values(by="nna02", ascending=False)

    # Select the top 5 rows
    top_5_df = sorted_df.head(5)

    # Return the top 5 rows
    return top_5_df