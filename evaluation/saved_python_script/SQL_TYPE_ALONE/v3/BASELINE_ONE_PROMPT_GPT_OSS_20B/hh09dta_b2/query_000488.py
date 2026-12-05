import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    
    # Merge portad and ah on folio and ls
    df_merged = pd.merge(df_portad, df_ah, on=["folio", "ls"], how="inner")
    
    # Filter for Oaxaca (ent == 20) and HHM owns living house (ah03a == 1)
    df_filtered = df_merged[(df_merged["ent"] == 20) & (df_merged["ah03a"] == 1)]
    
    # Merge with in on folio
    df_final = pd.merge(df_filtered, df_in, on="folio", how="inner")
    
    # Filter for Amount received directly Other Government Program > 0
    df_final = df_final[df_final["in02a10"] > 0]
    
    # Compute average age
    avg_age = df_final["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})