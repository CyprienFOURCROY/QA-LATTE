import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_ah[['folio', 'ah03d']], on='folio', how='inner')
    df = df.merge(df_crh[['folio', 'crh02_1', 'crh02_2']], on='folio', how='inner')
    
    # Filter conditions
    df_filtered = df[
        (df['edad'] >= 25) &
        (df['ah03d'] == 1) &
        (df['crh02_1'] == 1)
    ]
    
    # Group by state (ent) and compute mean and count
    result = (
        df_filtered
        .groupby('ent')
        .agg(
            average_crh02_2=('crh02_2', 'mean'),
            count=('folio', 'size')
        )
        .reset_index()
        .sort_values('average_crh02_2', ascending=False)
        .head(5)
    )
    
    return result[['ent', 'average_crh02_2', 'count']]