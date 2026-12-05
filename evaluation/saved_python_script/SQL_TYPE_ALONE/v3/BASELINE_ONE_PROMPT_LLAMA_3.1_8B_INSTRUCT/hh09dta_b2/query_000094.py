import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    filtered_df = df_nna[df_nna["nna01"] == 1]

    # Merge the filtered households with the portad table
    merged_df = pd.merge(filtered_df, df_portad, on="folio")

    # Group by "State" and calculate the average "Age Interviewed"
    grouped_df = merged_df.groupby("ent")["edad"].mean().reset_index()

    # Sort the grouped DataFrame by the average "Age Interviewed" in descending order
    sorted_df = grouped_df.sort_values(by="edad", ascending=False)

    # Select the top 5 rows
    top_5_df = sorted_df.head(5)

    return top_5_df