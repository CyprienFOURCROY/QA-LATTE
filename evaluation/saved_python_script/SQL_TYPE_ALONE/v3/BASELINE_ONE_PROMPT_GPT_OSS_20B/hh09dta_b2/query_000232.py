import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    
    # Merge tables on household ID
    df = (
        df_portad.merge(df_ah[['folio', 'ah04a_2']], on='folio', how='inner')
        .merge(df_nna[['folio', 'nna01']], on='folio', how='inner')
    )
    
    # Keep one row per household
    df = df.drop_duplicates(subset='folio')
    
    # Filter households in Oaxaca (ent == 20)
    df_oaxaca = df[df['ent'] == 20]
    
    # Compute average Value living house for households with non‑ag business = Yes
    avg_value = (
        df_oaxaca[df_oaxaca['nna01'] == 1]['ah04a_2']
        .mean()
    )
    
    # Select households with Value living house greater than the average
    df_filtered = df_oaxaca[df_oaxaca['ah04a_2'] > avg_value]
    
    # Get top 4 households by Value living house
    result = (
        df_filtered
        .sort_values(by='ah04a_2', ascending=False)
        .head(4)
        .loc[:, ['folio', 'ah04a_2']]
        .rename(columns={'folio': 'Household ID', 'ah04a_2': 'Value living house'})
    )
    
    return result.reset_index(drop=True)