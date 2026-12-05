import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Merge relevant columns
    df = (
        df_portad.merge(df_crh[["folio", "crh02_1", "crh02_2"]], on="folio", how="inner")
        .merge(df_vlh[["folio", "vlh04"]], on="folio", how="inner")
    )
    
    # Filter households with crh02_1 == 1 (Value) and vlh04 not equal to 1 (Very safe) or missing
    df = df[(df["crh02_1"] == 1) & ((df["vlh04"] != 1) | (df["vlh04"].isna()))]
    
    # Replace missing crh02_2 with 0
    df["crh02_2_filled"] = df["crh02_2"].fillna(0)
    
    # Group by state (ent) and vlh04, compute required aggregates
    result = (
        df.groupby(["ent", "vlh04"], dropna=False)
        .agg(
            avg_crh02_2=("crh02_2_filled", "mean"),
            avg_edad=("edad", "mean"),
            count=("folio", "count")
        )
        .reset_index()
        .sort_values("avg_crh02_2", ascending=False)
        .head(10)
    )
    
    return result