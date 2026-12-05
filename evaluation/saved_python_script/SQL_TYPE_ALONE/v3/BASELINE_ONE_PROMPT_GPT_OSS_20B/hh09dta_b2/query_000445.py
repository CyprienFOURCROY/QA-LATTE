import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_in = tables["ii_in"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_in, on='folio').merge(df_crh, on='folio')
    
    # Apply filters
    mask = (
        (df['edad'] > 65) &
        (df['in02a10'] > 0) &
        (df['crh03_1'] == 1)
    )
    df_filtered = df[mask]
    
    # Compute average crh03_2 per state (ent)
    result = (
        df_filtered
        .groupby('ent')['crh03_2']
        .mean()
        .reset_index()
        .rename(columns={'crh03_2': 'average_crh03_2'})
        .sort_values('average_crh03_2', ascending=False)
        .head(5)
    )
    
    return result