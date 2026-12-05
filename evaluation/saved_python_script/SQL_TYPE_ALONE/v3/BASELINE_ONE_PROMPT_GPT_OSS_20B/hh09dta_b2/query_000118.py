import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad["ent"] == 20]
    
    # Merge with vlh on folio
    df_merged = df_oaxaca.merge(df_vlh, on="folio", how="inner")
    
    # Merge with ah on folio and ls
    df_merged = df_merged.merge(df_ah, on=["folio", "ls"], how="inner")
    
    # Apply conditions: unsafe or very unsafe, and owns living house
    df_filtered = df_merged[
        (df_merged["vlh04"].isin([3, 4])) &
        (df_merged["ah03a"] == 1)
    ]
    
    # Compute average Value living house (ah04a_2) ignoring NaNs
    avg_value = df_filtered["ah04a_2"].mean(skipna=True)
    
    # Filter rows where Value living house > average
    df_result = df_filtered[df_filtered["ah04a_2"] > avg_value]
    
    # Select required columns and rename
    df_result = df_result[["folio", "ls", "ah04a_2"]].rename(
        columns={"folio": "Household ID", "ls": "Individual ID", "ah04a_2": "Value living house"}
    )
    
    return df_result.reset_index(drop=True)