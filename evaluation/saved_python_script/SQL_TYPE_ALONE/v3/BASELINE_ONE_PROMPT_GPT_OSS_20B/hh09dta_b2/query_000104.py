import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_portad = tables["ii_portad"]
    
    # Households where crh02_1 == 1 (Value)
    households_value = df_crh.loc[df_crh["crh02_1"] == 1, "folio"]
    
    # Count individuals per household
    counts = df_portad.groupby("folio").size().reset_index(name="count")
    
    # Filter counts for households with crh02_1 == 1
    counts_value = counts[counts["folio"].isin(households_value)]
    
    # Get maximum count
    max_count = counts_value["count"].max()
    
    return pd.DataFrame({"max_count": [max_count]})