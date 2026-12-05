import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    value_households = df_crh[df_crh["crh02_1"] == 1]
    
    # Merge value households with portad table to get the number of interviewed persons
    merged = pd.merge(value_households, df_portad, on="folio")
    
    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    value_households = merged[merged["crh02_1"] == 1]
    
    # Group by household ID and get the maximum number of interviewed persons
    max_interviewed = value_households.groupby("folio")["rel"].count().max()
    
    return pd.DataFrame({"max_interviewed": [max_interviewed]})