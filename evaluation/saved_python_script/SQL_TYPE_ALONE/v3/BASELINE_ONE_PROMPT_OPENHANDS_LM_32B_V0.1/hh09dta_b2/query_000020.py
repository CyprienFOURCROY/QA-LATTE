import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns/shares non-ag business
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]

    # Calculate the average "Amount received directly Other Government Program"
    avg_other_gov_program = df_in["in02a10"].mean()

    # Merge portad and in tables on folio
    df_merged = pd.merge(df_portad, df_in, on="folio")

    # Replace NaN values with 0 for "Amount received directly Other Government Program"
    df_merged["in02a10"] = df_merged["in02a10"].fillna(0)

    # Filter households where total "Amount received directly Other Government Program" is greater than the average
    df_filtered = df_merged[df_merged["in02a10"] > avg_other_gov_program]

    # Get the top 10 households with the highest total "Amount received directly Other Government Program"
    df_top_10 = df_filtered.sort_values(by="in02a10", ascending=False).head(10)

    # Get the full information of these households
    result = pd.merge(df_top_10, df_nna, on="folio")

    return result