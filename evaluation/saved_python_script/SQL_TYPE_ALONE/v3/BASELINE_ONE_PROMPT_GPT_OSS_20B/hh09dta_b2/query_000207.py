import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    
    # Merge tables on household ID and individual ID
    df = df_portad.merge(df_inr[['folio', 'ls', 'inr02a']], on=['folio', 'ls'], how='inner')
    df = df.merge(df_ah[['folio', 'ls', 'ah03a', 'ah04a_1', 'ah04a_2']], on=['folio', 'ls'], how='inner')
    
    # Filter for Oaxaca (ent==20), owns living house (ah03a==1), and produces/sells dairy food (inr02a==1)
    df_filtered = df[(df['ent'] == 20) & (df['ah03a'] == 1) & (df['inr02a'] == 1)]
    
    # Compute average Value living house, ignoring missing values
    avg_val = df_filtered['ah04a_2'].mean()
    
    # Select households with Value living house less than the average
    result = df_filtered[df_filtered['ah04a_2'] < avg_val][['folio', 'edad', 'ah04a_2']].reset_index(drop=True)
    
    return result