import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_in, on="folio", how="inner").merge(df_crh, on="folio", how="inner")
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df[df["ent"] == 20]
    
    # Compute average crh03_2 for households with in02a10 > 0
    df_avg = df_oaxaca[df_oaxaca["in02a10"] > 0]
    avg_value = df_avg["crh03_2"].mean()
    
    # Select households with crh03_2 greater than the average
    result = df_oaxaca[df_oaxaca["crh03_2"] > avg_value][["folio", "edad", "crh03_2"]]
    
    return result.reset_index(drop=True)