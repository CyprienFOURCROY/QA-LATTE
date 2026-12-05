import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter ii_in for "Amount received directly Other Government Program" > 0
    # Column name: in02a10
    df_in_filtered = df_in[df_in["in02a10"] > 0]

    # Filter ii_ah for "HHM owns motor vehicle?" == "Yes"
    # Column name: ah03d
    # Note: The sample shows values like 3.0 (No) and 1.0 (Yes). We assume 1 is Yes.
    df_ah_filtered = df_ah[df_ah["ah03d"] == 1.0]

    # Merge ii_in and ii_ah on folio
    df_merged = df_in_filtered.merge(df_ah_filtered, on="folio", how="inner")

    # Merge with ii_portad on folio to get 'edad'
    df_final = df_merged.merge(df_portad, on="folio", how="inner")

    # Filter for 'edad' > 18
    df_final = df_final[df_final["edad"] > 18]

    return df_final