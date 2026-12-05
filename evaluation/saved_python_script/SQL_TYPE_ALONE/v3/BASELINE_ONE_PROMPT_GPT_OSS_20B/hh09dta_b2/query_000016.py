import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]
    
    # Filter households where HHM owns/shares non-ag business is Yes (nna01 == 1)
    df_nna_yes = df_nna[df_nna["nna01"] == 1]
    
    # Merge with in table to get the amount received directly Other Government Program
    df_merged = pd.merge(df_nna_yes, df_in[["folio", "in02a10"]], on="folio", how="left")
    
    # Treat missing values as 0
    df_merged["in02a10"] = df_merged["in02a10"].fillna(0)
    
    # Get state per household from ii_portad (first ent per folio)
    df_state = df_portad.groupby("folio")["ent"].first().reset_index()
    
    # Merge state into the merged dataframe
    df_merged = pd.merge(df_merged, df_state, on="folio", how="left")
    
    # Aggregate by state
    result = (
        df_merged.groupby("ent")
        .agg(total_amount=("in02a10", "sum"),
             household_count=("folio", "nunique"))
        .reset_index()
    )
    
    # Filter states with total amount >= 10000
    result = result[result["total_amount"] >= 10000]
    
    # Sort by total amount descending
    result = result.sort_values(by="total_amount", ascending=False)
    
    return result