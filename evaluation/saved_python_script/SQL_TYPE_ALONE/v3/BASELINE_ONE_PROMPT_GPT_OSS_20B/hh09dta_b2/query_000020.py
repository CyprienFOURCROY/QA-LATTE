import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_inr = tables["ii_inr"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]
    
    # Compute average of in02a10 ignoring NaNs
    avg_in02a10 = df_in["in02a10"].mean(skipna=True)
    
    # Filter households with nna01 == 1 and in02a10 > avg (treat NaN as 0 for comparison)
    filtered = df_nna[df_nna["nna01"] == 1].merge(
        df_in[["folio", "in02a10"]],
        on="folio",
        how="inner"
    )
    filtered = filtered[filtered["in02a10"].fillna(0) > avg_in02a10]
    
    # Sort by in02a10 descending (treat NaN as 0) and take top 10
    top10 = filtered.sort_values(
        by="in02a10",
        ascending=False,
        na_position="last"
    ).head(10)
    
    # Merge with other tables to get all recorded information
    result = top10.merge(df_portad, on="folio", how="left") \
                  .merge(df_inr, on="folio", how="left") \
                  .merge(df_se, on="folio", how="left")
    
    return result