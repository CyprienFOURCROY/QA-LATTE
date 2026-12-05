import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]
    
    # Merge in and inr on folio
    df_merged = pd.merge(df_in, df_inr, on="folio", how="inner")
    
    # Filter households: Liconsa Milk Yes (in03a == 1) and no dairy production/sale (inr02a == 3)
    df_filtered = df_merged[(df_merged["in03a"] == 1) & (df_merged["inr02a"] == 3)]
    
    # Merge with portad to get state and age
    df_final = pd.merge(df_filtered, df_portad[["folio", "ent", "edad"]], on="folio", how="inner")
    
    # Group by state, compute average age and count
    result = (
        df_final.groupby("ent")
        .agg(average_age=("edad", "mean"),
             count=("folio", "count"))
        .reset_index()
        .sort_values(by="average_age", ascending=False)
        .head(5)
    )
    
    return result