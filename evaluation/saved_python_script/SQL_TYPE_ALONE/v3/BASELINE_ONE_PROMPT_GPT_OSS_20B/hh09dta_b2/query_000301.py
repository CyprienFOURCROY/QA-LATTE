import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_inr = tables["ii_inr"]
    
    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_su[['folio', 'su01']], on='folio', how='inner')
    df_merged = df_merged.merge(df_inr[['folio', 'inr02c']], on='folio', how='inner')
    
    # Filter households where su01 == 1 (Yes) and inr02c == 1 (Yes)
    df_filtered = df_merged[(df_merged['su01'] == 1) & (df_merged['inr02c'] == 1)]
    
    # Group by state ('ent') and compute average age and count
    result = (
        df_filtered
        .groupby('ent')
        .agg(average_age=('edad', 'mean'), count=('folio', 'nunique'))
        .reset_index()
    )
    
    # Keep only groups with average age > 40
    result = result[result['average_age'] > 40]
    
    return result[['ent', 'average_age', 'count']]