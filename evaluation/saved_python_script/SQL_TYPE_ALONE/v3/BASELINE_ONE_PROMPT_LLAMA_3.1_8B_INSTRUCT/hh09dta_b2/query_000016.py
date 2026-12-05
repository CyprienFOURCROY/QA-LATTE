import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households whose "HHM owns/shares non-ag business" is "Yes"
    df_nna_filtered = df_nna[df_nna["nna01"] == 1]
    
    # Merge the filtered households with the ii_in table
    df_merged = pd.merge(df_nna_filtered, df_in, on="folio")
    
    # Filter households whose "State" is not missing
    df_merged = df_merged.dropna(subset=["ent"])
    
    # Group by "State" and calculate the total "Amount received directly Other Government Program" (missing values count as 0)
    # and the number of households
    df_grouped = df_merged.groupby("ent")[["in02a10_1", "in02a10_2"]].apply(lambda x: pd.Series({
        "total_amount": x["in02a10_2"].fillna(0).astype(float).sum(),
        "num_households": x["in02a10_2"].notna().sum()
    })).reset_index()
    
    # Filter households whose total "Amount received directly Other Government Program" is at least 10000
    df_filtered = df_grouped[df_grouped["total_amount"] >= 10000]
    
    # Sort the households by the total "Amount received directly Other Government Program" in descending order
    df_sorted = df_filtered.sort_values("total_amount", ascending=False)
    
    return df_sorted