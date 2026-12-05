import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    # Merge on household ID
    df = df_portad.merge(df_ah, on="folio", how="inner")
    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df[df["ent"] == 20]
    # Filter Value living house > 0
    df_oaxaca = df_oaxaca[df_oaxaca["ah04a_2"] > 0]
    # Filter motor car yes (ah03d1 == 1)
    df_oaxaca = df_oaxaca[df_oaxaca["ah03d1"] == 1]
    # Compute average Value living house
    avg_val = df_oaxaca["ah04a_2"].mean()
    # Filter households with Value living house > average
    df_filtered = df_oaxaca[df_oaxaca["ah04a_2"] > avg_val]
    # Sort by Value living house descending and take top 3
    result = df_filtered.sort_values("ah04a_2", ascending=False).head(3)
    # Select required columns
    return result[["folio", "ent", "ah04a_2", "ah03d1"]].reset_index(drop=True)