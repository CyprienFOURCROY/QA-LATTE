import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households for which the answer to "HHM owns living house?" is "Yes"
    df_filtered = df_crh[df_crh["ah03a"] == 1]
    
    # Merge the filtered households with the portad table
    df_merged = pd.merge(df_filtered, df_portad, on="folio")
    
    # Group by "State" and calculate the average "Age Interviewed"
    df_grouped = df_merged.groupby("ent")["edad"].mean().reset_index()
    
    return df_grouped