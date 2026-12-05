import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households where "Feel safe at home?" is "Very safe" (vlh04 == 1)
    safe_folios = df_vlh.loc[df_vlh["vlh04"] == 1, "folio"].unique()
    
    # Filter households where "HHM decide money selling: meat" is "The respondent" (inr05c_1 == 1)
    meat_folios = df_inr.loc[df_inr["inr05c_1"] == 1, "folio"].unique()
    
    # Intersection of folios satisfying both conditions
    common_folios = np.intersect1d(safe_folios, meat_folios)
    
    # Select rows from ii_portad for these households
    df_filtered = df_portad[df_portad["folio"].isin(common_folios)]
    
    # Group by state (ent) and compute average age and number of households
    result = (
        df_filtered.groupby("ent")
        .agg(average_age=("edad", "mean"), count=("folio", pd.Series.nunique))
        .reset_index()
        .sort_values("average_age", ascending=False)
        .head(5)
    )
    
    return result