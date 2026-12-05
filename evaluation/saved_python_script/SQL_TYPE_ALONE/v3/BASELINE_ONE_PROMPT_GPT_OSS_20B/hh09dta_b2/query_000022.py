import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_se = tables["ii_se"]
    
    # Merge tables on household ID (folio)
    df = df_portad.merge(df_crh[['folio', 'crh04_2']], on='folio', how='inner')
    df = df.merge(df_se[['folio', 'se01e']], on='folio', how='inner')
    
    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df[df['ent'] == 20]
    
    # Compute average of crh04_2 ignoring missing values
    avg_crh04_2 = df_oaxaca['crh04_2'].mean()
    
    # Filter households with crh04_2 > average and se01e in [1, 3]
    result = df_oaxaca[
        (df_oaxaca['crh04_2'] > avg_crh04_2) &
        (df_oaxaca['se01e'].isin([1, 3]))
    ]
    
    # Select and rename required columns
    return result[['folio', 'crh04_2', 'se01e']].rename(
        columns={
            'folio': 'Household ID',
            'crh04_2': 'Value pesos total debts + interests',
            'se01e': 'Last 5 years HH: lost total crop'
        }
    )