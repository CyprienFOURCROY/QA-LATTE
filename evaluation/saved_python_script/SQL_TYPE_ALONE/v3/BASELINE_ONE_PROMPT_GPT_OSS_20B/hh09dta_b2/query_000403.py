import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df = df_portad.merge(df_nna, on="folio").merge(df_crh, on="folio")
    df_oaxaca = df[df["ent"] == 20]
    df_filtered = df_oaxaca[(df_oaxaca["nna01"] == 1) & (df_oaxaca["crh02_1"] == 1)]
    avg_age_all = df_filtered["edad"].mean()
    df_age_filtered = df_filtered[df_filtered["edad"] > avg_age_all]
    avg_age_filtered = df_age_filtered["edad"].mean()
    return pd.DataFrame({"average_age": [avg_age_filtered]})