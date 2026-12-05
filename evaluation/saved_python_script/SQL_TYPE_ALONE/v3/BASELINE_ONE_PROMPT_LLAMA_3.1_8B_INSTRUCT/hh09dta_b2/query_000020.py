import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Calculate average "Amount received directly Other Government Program"
    avg_in02a10 = df_in["in02a10_1"].add(df_in["in02a10_2"], fill_value=0).mean()

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_portad_yes_nna01 = df_portad[df_portad["nna01"] == 1]

    # Merge with "ii_in" table
    df_portad_yes_nna01 = pd.merge(df_portad_yes_nna01, df_in, on="folio")

    # Filter households whose total "Amount received directly Other Government Program" is greater than the average
    df_portad_yes_nna01 = df_portad_yes_nna01[df_portad_yes_nna01["in02a10_1"].add(df_portad_yes_nna01["in02a10_2"], fill_value=0) > avg_in02a10]

    # Group by "folio" and sum "Amount received directly Other Government Program"
    df_portad_yes_nna01 = df_portad_yes_nna01.groupby("folio")["in02a10_1"].add(df_portad_yes_nna01["in02a10_2"], fill_value=0).sum().reset_index()

    # Sort by total "Amount received directly Other Government Program" in descending order
    df_portad_yes_nna01 = df_portad_yes_nna01.sort_values(by="in02a10_1", ascending=False)

    # Select the top 10 households
    df_portad_yes_nna01 = df_portad_yes_nna01.head(10)

    # Merge with original "ii_portad" table to get all recorded information
    df_portad_yes_nna01 = pd.merge(df_portad_yes_nna01, df_portad, on="folio")

    return df_portad_yes_nna01