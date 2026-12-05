import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Calculate average "Amount received directly Other Government Program"
    avg_in02a10 = df_in["in01a10_1"].add(df_in["in01a10_2"], fill_value=0).mean()

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    # and whose total "Amount received directly Other Government Program" is greater than the average
    filtered_df = df_portad.merge(df_in, on="folio")
    filtered_df = filtered_df.merge(df_nna, on="folio")
    filtered_df = filtered_df[(filtered_df["nna01"] == 1) & 
                              (filtered_df["in01a10_1"].add(filtered_df["in01a10_2"], fill_value=0) > avg_in02a10)]

    # Group by "folio" and sum "Amount received directly Other Government Program"
    grouped_df = filtered_df.groupby("folio")["in01a10_1"].add(filtered_df["in01a10_2"], fill_value=0).sum().reset_index()

    # Sort by total "Amount received directly Other Government Program" in descending order
    sorted_df = grouped_df.sort_values(by="in01a10_1", ascending=False)

    # Select the top 10 households
    top_10_df = sorted_df.head(10)

    # Merge with original data to get all recorded information
    result_df = top_10_df.merge(filtered_df, on="folio")

    return result_df