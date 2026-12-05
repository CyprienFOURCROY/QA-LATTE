import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]
    
    # Merge on folio and ls
    df = df_portad.merge(df_ah, on=["folio", "ls"], how="inner") \
                  .merge(df_in, on=["folio", "ls"], how="inner")
    
    # Filter conditions
    mask = (df["ah03d1"] == 1) & (df["in02a10"] > 0)
    filtered = df.loc[mask]
    
    # Compute average age
    avg_age = filtered["edad"].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})