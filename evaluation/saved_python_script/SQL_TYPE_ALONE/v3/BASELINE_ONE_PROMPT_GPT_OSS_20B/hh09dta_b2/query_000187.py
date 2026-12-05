import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    # Merge on household ID
    df = df_portad.merge(df_nna, on="folio", how="inner")
    # Compute average age for ls='01' and state 'Oaxaca' (ent==20)
    avg_age = df[(df["ls"] == "01") & (df["ent"] == 20)]["edad"].mean()
    # Filter households with ls='01', nna01==1 (Yes), and edad > avg_age
    result = df[(df["ls"] == "01") & (df["nna01"] == 1) & (df["edad"] > avg_age)]
    return result