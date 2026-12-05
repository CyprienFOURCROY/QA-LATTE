import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    
    # Compute average crh02_2 for households where crh02_1 == 1
    avg_crh02_2 = df_crh.loc[df_crh["crh02_1"] == 1, "crh02_2"].mean()
    
    # Merge tables to get individual-level data with household variables
    df = df_portad.merge(df_in, on="folio", how="inner") \
                  .merge(df_crh, on="folio", how="inner")
    
    # Apply filters
    mask = (
        (df["in02a10"] > 0) &
        (df["crh02_1"] == 1) &
        (df["crh01_1a"] == 1) &
        (df["crh02_2"] > avg_crh02_2) &
        (df["edad"] > 18)
    )
    df_filtered = df.loc[mask]
    
    # Compute results
    num_households = df_filtered["folio"].nunique()
    num_individuals = len(df_filtered)
    
    return pd.DataFrame(
        {"num_households": [num_households], "num_individuals": [num_individuals]}
    )