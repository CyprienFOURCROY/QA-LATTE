import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]
    
    df = df_portad.merge(df_nna, on="folio").merge(df_inr, on="folio")
    
    df_filtered = df[(df["nna01"] == 1) & (df["inr02a"] == 1) & (df["inr03a"] > 0)]
    
    overall_avg_qty = df_filtered["inr03a"].mean()
    
    result = (
        df_filtered
        .groupby("ent")
        .agg(avg_quantity=("inr03a", "mean"), avg_age=("edad", "mean"))
        .reset_index()
        .query("avg_quantity > @overall_avg_qty")
        .sort_values(by="avg_age", ascending=False)
    )
    
    return result.rename(columns={"ent": "State"})