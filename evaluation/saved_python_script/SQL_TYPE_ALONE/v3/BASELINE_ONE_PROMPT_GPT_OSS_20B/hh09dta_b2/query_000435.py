import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Aggregate the first non‑missing value of ah04a_2 per household
    value_series = df_ah.groupby('folio')['ah04a_2'].apply(
        lambda s: s.dropna().iloc[0] if not s.dropna().empty else np.nan
    )
    df_value = value_series.reset_index(name='ah04a_2')
    
    # Merge with household information
    df_merged = df_portad.merge(df_value, on='folio', how='inner')
    
    # Keep only households with a non‑missing value
    df_filtered = df_merged.dropna(subset=['ah04a_2'])
    
    # Compute average and count per state
    result = (
        df_filtered
        .groupby('ent')
        .agg(
            average_value_living_house=('ah04a_2', 'mean'),
            household_count=('folio', 'nunique')
        )
        .reset_index()
        .sort_values('average_value_living_house', ascending=False)
    )
    
    return result