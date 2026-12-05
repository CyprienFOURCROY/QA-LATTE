import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad["ent"] == 20]["folio"].unique()
    
    # Filter vlh table for Oaxaca households
    oaxaca_vlh = df_vlh[df_vlh["folio"].isin(oaxaca_households)]
    
    # Calculate the average of 'vlh18a' for Oaxaca households
    avg_vlh18a = oaxaca_vlh["vlh18a"].mean()
    
    # Find households with 'vlh18a' greater than the average
    result = df_vlh[df_vlh["vlh18a"] > avg_vlh18a][["folio", "vlh18a"]]
    
    return result