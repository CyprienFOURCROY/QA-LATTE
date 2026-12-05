import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]
    
    # Compute average age for households where HHM owns living house (ah03a == 1)
    avg_age = df_portad[df_ah["ah03a"] == 1]["edad"].mean()
    
    # Filter households with age greater than the average
    df_filtered = df_portad[df_portad["edad"] > avg_age]
    
    # Merge all tables on 'folio'
    df_merged = df_filtered.merge(df_ah, on="folio", how="inner")
    df_merged = df_merged.merge(df_crh, on="folio", how="inner")
    df_merged = df_merged.merge(df_nna, on="folio", how="inner")
    df_merged = df_merged.merge(df_inr, on="folio", how="inner")
    
    return df_merged