import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    # Merge with nna table on folio
    df = df_oaxaca.merge(df_nna, on="folio", how="inner")
    # Keep only households that own/share non-ag business (nna01 == 1)
    df = df[df["nna01"] == 1]
    # Compute average of nna02 ignoring NaNs
    avg_nna02 = df["nna02"].mean()
    # Filter households with nna02 greater than the average
    result = df[df["nna02"] > avg_nna02][["folio", "nna02"]].reset_index(drop=True)
    return result