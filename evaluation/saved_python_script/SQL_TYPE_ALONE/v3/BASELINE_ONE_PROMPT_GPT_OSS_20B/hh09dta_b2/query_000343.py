import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_crh[['folio', 'crh01_1a']], on='folio', how='inner')
    df = df.merge(df_ah[['folio', 'ah03d']], on='folio', how='inner')
    
    # Apply filters
    filtered = df[
        (df['ent'] == 20) &  # Oaxaca
        (df['crh01_1a'] == 1) &  # Do not have savings
        (df['ah03d'] == 1) &  # Motor vehicle yes
        (df['edad'] > 50)
    ]
    
    # Sort by age descending and take top 4
    result = filtered[['folio', 'edad', 'ent']].sort_values(
        by='edad', ascending=False
    ).head(4).reset_index(drop=True)
    
    return result