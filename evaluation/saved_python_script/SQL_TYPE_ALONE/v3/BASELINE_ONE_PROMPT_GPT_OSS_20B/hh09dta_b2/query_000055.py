import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    
    # Filter households that answered Yes to Liconsa Milk (in03b == 1)
    df_inr_yes = df_inr[df_inr["in03b"] == 1.0]
    
    # Compute total Value electronic device per household (ah04e_2)
    electronic_sum = (
        df_ah.groupby("folio")["ah04e_2"]
        .sum(min_count=1)
        .fillna(0)
        .reset_index()
        .rename(columns={"ah04e_2": "total_electronic_value"})
    )
    
    # Merge to get households with Yes and their electronic value
    df_filtered = pd.merge(df_inr_yes, electronic_sum, on="folio", how="inner")
    
    # Get top 10 households by electronic value
    top_folios = (
        df_filtered.sort_values("total_electronic_value", ascending=False)
        .head(10)["folio"]
        .tolist()
    )
    
    # Merge all tables on folio
    df_merged = df_portad.merge(df_inr, on="folio", how="inner", suffixes=("", "_inr"))
    df_merged = df_merged.merge(df_ah, on="folio", how="inner", suffixes=("", "_ah"))
    df_merged = df_merged.merge(df_in, on="folio", how="inner", suffixes=("", "_in"))
    
    # Filter to top households
    result = df_merged[df_merged["folio"].isin(top_folios)].copy()
    
    return result