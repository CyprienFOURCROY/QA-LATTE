import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_in = tables["ii_in"][["folio", "in02a10", "in03a"]].drop_duplicates(subset=["folio"])
    df_portad = tables["ii_portad"][["folio", "edad"]].drop_duplicates(subset=["folio"])
    
    df = df_in.merge(df_portad, on="folio", how="inner")
    
    mask_base = (
        (df["in03a"] == 3) &
        (df["edad"] >= 18) &
        (df["in02a10"] > 0)
    )
    avg_val = df.loc[mask_base, "in02a10"].mean()
    
    mask_candidates = (
        (df["in02a10"] > 0) &
        (df["edad"] >= 18) &
        (df["in02a10"] > avg_val)
    )
    
    result = (
        df.loc[mask_candidates, ["folio", "in02a10"]]
        .sort_values(by=["in02a10", "folio"], ascending=[False, True])
        .head(10)
        .rename(columns={
            "folio": "Household ID",
            "in02a10": "Amount received directly Other Government Program"
        })
        .reset_index(drop=True)
    )
    
    return result