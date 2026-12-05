import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_vlh = tables["ii_vlh"]
    
    # Households that feel unsafe or very unsafe
    unsafe_folios = df_vlh.loc[df_vlh["vlh04"].isin([3, 4]), "folio"].unique()
    
    # Households that received Liconsa Milk
    milk_folios = df_in.loc[df_in["in03a"] == 1, "folio"].unique()
    
    # Intersection: households meeting both criteria
    special_folios = np.intersect1d(unsafe_folios, milk_folios)
    
    # Count total households per state
    total_counts = (
        df_portad.groupby("ent")["folio"]
        .nunique()
        .reset_index(name="total_households")
    )
    
    # Count special households per state
    special_counts = (
        df_portad[df_portad["folio"].isin(special_folios)]
        .groupby("ent")["folio"]
        .nunique()
        .reset_index(name="special_households")
    )
    
    # Merge counts
    merged = pd.merge(total_counts, special_counts, on="ent", how="left")
    merged["special_households"] = merged["special_households"].fillna(0).astype(int)
    
    # Filter states with at least 100 households
    filtered = merged[merged["total_households"] >= 100]
    
    # Sort by number of special households descending and take top 5
    result = (
        filtered.sort_values("special_households", ascending=False)
        .head(5)
        .rename(columns={"ent": "State"})
        .reset_index(drop=True)
    )
    
    return result