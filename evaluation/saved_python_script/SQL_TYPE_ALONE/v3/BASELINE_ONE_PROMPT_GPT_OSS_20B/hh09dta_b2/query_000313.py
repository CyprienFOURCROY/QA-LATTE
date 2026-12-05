import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Keep only head of household rows (ls == 1) with motor vehicle ownership
    df_ah_hhm = df_ah[(df_ah["ls"] == 1) & (df_ah["ah03d"] == 1)][["folio"]]
    
    # Keep only head of household rows (ls == 1) with dairy production/sale
    df_inr_hhm = df_inr[(df_inr["ls"] == 1) & (df_inr["inr02a"] == 1)][["folio"]]
    
    # Merge to get households satisfying all conditions
    df_filtered = (
        df_oaxaca.merge(df_ah_hhm, on="folio", how="inner")
        .merge(df_inr_hhm, on="folio", how="inner")
    )
    
    # Compute average age
    avg_age = df_filtered["edad"].mean()
    
    # Count households with age greater than average
    count = (df_filtered["edad"] > avg_age).sum()
    
    return pd.DataFrame({"count": [count]})