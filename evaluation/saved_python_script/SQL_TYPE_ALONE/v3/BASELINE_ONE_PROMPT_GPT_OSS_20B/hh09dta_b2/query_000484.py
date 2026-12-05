import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_inr = tables["ii_inr"]
    
    # Merge tables on folio
    df = df_se.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    df = df.merge(df_inr[['folio', 'inr03a']], on='folio', how='left')
    
    # Replace missing inr03a with 0
    df['inr03a'] = df['inr03a'].fillna(0)
    
    # Filter households where lost viv/neg natural disaster is Yes (se01d == 1)
    df_filtered = df[df['se01d'] == 1]
    
    # Compute average inr03a per state
    avg_by_state = (
        df_filtered
        .groupby('ent', as_index=False)['inr03a']
        .mean()
        .rename(columns={'inr03a': 'average_inr03a'})
    )
    
    # Get top 2 states by average
    top2 = avg_by_state.sort_values('average_inr03a', ascending=False).head(2)
    
    return top2[['ent', 'average_inr03a']]