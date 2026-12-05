import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_crh[['folio', 'crh02_1']], on='folio', how='inner')
    df = df.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    
    # Filter households: unsafe or very unsafe at home, and value for money owed
    df_filtered = df[(df['vlh04'].isin([3, 4])) & (df['crh02_1'] == 1)]
    
    # Compute average age per state
    df_group = (
        df_filtered
        .groupby('ent', as_index=False)['edad']
        .mean()
        .rename(columns={'edad': 'average_age'})
    )
    
    # Get top 10 states by average age
    df_top10 = df_group.sort_values('average_age', ascending=False).head(10)
    
    return df_top10