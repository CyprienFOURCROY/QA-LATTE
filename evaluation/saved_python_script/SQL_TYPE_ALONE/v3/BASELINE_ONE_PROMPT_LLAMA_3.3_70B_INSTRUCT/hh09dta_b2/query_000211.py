import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1.0]

    # Merge the two dataframes on "folio"
    df_merged = pd.merge(df_portad, df_nna_filtered, on="folio")

    # Group by "ent" (State) and calculate the average "edad" (Age Interviewed)
    df_grouped = df_merged.groupby("ent")["edad"].mean().reset_index()

    # Filter the results to include only those whose average "Age Interviewed" is greater than 35
    df_filtered = df_grouped[df_grouped["edad"] > 35]

    # Sort the results from the highest to the lowest average "Age Interviewed"
    df_sorted = df_filtered.sort_values(by="edad", ascending=False)

    return df_sorted