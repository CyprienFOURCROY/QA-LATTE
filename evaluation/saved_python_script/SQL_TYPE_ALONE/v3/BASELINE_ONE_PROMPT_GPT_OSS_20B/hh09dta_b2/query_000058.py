import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Convert Individual ID to numeric for joining
    df_portad = df_portad.copy()
    df_ah = df_ah.copy()
    df_portad["ls_num"] = df_portad["ls"].astype(float)
    df_ah["ls_num"] = df_ah["ls"].astype(float)
    
    # Merge tables on folio and Individual ID
    df = df_portad.merge(df_ah[["folio", "ls_num", "ah03a"]], on=["folio", "ls_num"], how="inner")
    df = df.merge(df_crh[["folio", "crh02_1"]], on="folio", how="inner")
    
    # Filter conditions
    df = df[(df["ls_num"] == 1.0) & (df["ah03a"] == 1) & (df["crh02_1"] == 1)]
    
    # Group by state and compute average age and count
    result = (
        df.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("edad", "count"))
        .reset_index()
        .sort_values("average_age", ascending=False)
        .head(5)
    )
    
    # Rename columns
    result = result.rename(columns={"ent": "State"})
    
    return result