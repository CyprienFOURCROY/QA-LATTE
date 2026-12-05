import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter ii_ah for "HHM owns motor car?" == Yes (1)
    # Column: ah03d1
    mask_ah = df_ah["ah03d1"] == 1.0

    # Filter ii_in for "Amount received directly Other Government Program" > 0
    # Column: in02a10
    mask_in = df_in["in02a10"] > 0.0

    # Join the two filtered datasets on 'folio'
    # We need to ensure we are matching the same household
    df_ah_filtered = df_ah[mask_ah]
    df_in_filtered = df_in[mask_in]

    # Merge on 'folio'
    merged = pd.merge(df_ah_filtered, df_in_filtered, on="folio", how="inner")

    # Now we need to join with ii_portad to get 'edad'
    # The question asks for average age computed over all households satisfying the conditions.
    # The conditions are on the household level (ah03d1 and in02a10).
    # So we merge the result with ii_portad on 'folio'.
    # Note: ii_portad has one row per individual, but the condition is per household.
    # We should merge and then group by 'folio' to get the average age per household, 
    # or simply average all ages in the merged result if we assume the condition applies to the household.
    # The question says "computed over all households", implying we average the ages of individuals in those households.
    
    df_merged = pd.merge(merged, df_portad, on="folio", how="inner")

    # Calculate the mean of 'edad'
    avg_age = df_merged["edad"].mean()

    return pd.DataFrame({"average_age": [avg_age]})