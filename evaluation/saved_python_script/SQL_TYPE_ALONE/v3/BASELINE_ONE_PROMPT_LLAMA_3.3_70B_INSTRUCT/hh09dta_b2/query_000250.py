import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    df_portad = df_portad[df_portad['ent'] == 20.0]  # Filter by State "Oaxaca"
    df_vlh = df_vlh[(df_vlh['vlh04'] == 1.0) | (df_vlh['vlh04'] == 2.0)]  # Filter by "Feel safe at home?" is "Very safe" or "Safe"
    df_nna = df_nna[df_nna['nna01'] == 2.0]  # Filter by "HHM owns/shares non-ag business" is "No"

    df_portad = pd.merge(df_portad, df_vlh, on='folio', how='inner')
    df_portad = pd.merge(df_portad, df_nna, on='folio', how='inner')

    avg_age = df_portad['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})