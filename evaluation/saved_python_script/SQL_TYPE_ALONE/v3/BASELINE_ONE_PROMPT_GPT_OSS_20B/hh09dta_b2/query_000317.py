import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_in[['folio', 'in02a2']], on='folio', how='inner')
    df = df.merge(df_nna[['folio', 'nna01']], on='folio', how='inner')
    
    # Compute average age for households with nna01 == 1 (Yes)
    avg_age = df.loc[df['nna01'] == 1, 'edad'].mean()
    
    # Filter households with in02a2 > 0 and edad >= avg_age
    filtered = df[(df['in02a2'] > 0) & (df['edad'] >= avg_age)]
    
    # Select required columns and sort by edad ascending
    result = filtered[['folio', 'edad', 'ent', 'in02a2']].sort_values('edad').head(11)
    
    return result.reset_index(drop=True)