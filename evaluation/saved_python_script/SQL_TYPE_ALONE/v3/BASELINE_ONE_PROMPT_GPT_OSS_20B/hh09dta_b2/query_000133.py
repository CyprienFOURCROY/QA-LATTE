import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]
    
    # Merge relevant tables on 'folio'
    df = (
        df_portad.merge(df_se[['folio', 'se01d']], on='folio', how='inner')
                .merge(df_nna[['folio', 'nna01']], on='folio', how='inner')
    )
    
    # Filter households with Individual ID '01', lost viv/neg natural disaster = Yes (1), and owns/shares non-ag business = Yes (1)
    df_filtered = df[(df['ls'] == '01') & (df['se01d'] == 1) & (df['nna01'] == 1)]
    
    # Group by state (ent) and compute count and average age
    result = (
        df_filtered.groupby('ent')
        .agg(Count=('folio', 'nunique'), Average_Age=('edad', 'mean'))
        .reset_index()
        .rename(columns={'ent': 'State'})
        .sort_values('Count', ascending=False)
        .head(5)
    )
    
    return result