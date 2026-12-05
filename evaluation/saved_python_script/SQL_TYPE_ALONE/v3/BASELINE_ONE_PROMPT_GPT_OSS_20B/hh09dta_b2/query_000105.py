import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    
    df = df_portad.merge(df_nna, on="folio", how="inner") \
                  .merge(df_crh, on="folio", how="inner")
    
    df_filtered = df[(df["nna01"] == 1) &
                     (df["crh04_1"] == 1) &
                     (df["crh04_2"] > 0) &
                     (df["edad"] >= 30)]
    
    result = (df_filtered.groupby("ent")
                     .agg(average_value=("crh04_2", "mean"),
                          count=("crh04_2", "size"))
                     .reset_index()
                     .sort_values("average_value", ascending=False)
                     .head(10)
                     .rename(columns={"ent": "State"}))
    
    return result