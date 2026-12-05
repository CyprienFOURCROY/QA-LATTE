import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    
    # Merge household-level data
    df_hh = df_portad.merge(df_crh, on="folio", how="inner")
    
    # Filter for Jalisco, no savings, no debts
    df_hh_filtered = df_hh[
        (df_hh["ent"] == 14) &
        (df_hh["crh01_1a"] == 1) &
        (df_hh["crh03_1"] == 3)
    ][["folio"]]
    
    # Determine households with a recorded motor car value
    # Aggregate by household: any non-NaN in ah04d1_1
    df_ah_agg = df_ah.groupby("folio")["ah04d1_1"].apply(lambda x: x.dropna().unique()).reset_index()
    df_ah_agg = df_ah_agg[df_ah_agg["ah04d1_1"].apply(lambda x: len(x) > 0)]
    
    # Flatten the unique values for grouping
    df_ah_agg = df_ah_agg.explode("ah04d1_1")
    
    # Merge with filtered households
    df_result = df_hh_filtered.merge(df_ah_agg, on="folio", how="inner")
    
    # Count households per motor car value
    result = (
        df_result.groupby("ah04d1_1")
        .agg(household_count=("folio", "nunique"))
        .reset_index()
        .sort_values("household_count", ascending=False)
    )
    
    return result