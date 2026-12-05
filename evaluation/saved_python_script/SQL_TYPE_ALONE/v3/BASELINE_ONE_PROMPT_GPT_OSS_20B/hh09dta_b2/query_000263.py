import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_vlh[['folio', 'vlh08a']], on='folio', how='inner')
    df = df.merge(df_se[['folio', 'se01d']], on='folio', how='inner')
    
    # Filter for Oaxaca (ent == 20), robbed yes (vlh08a == 1), no natural disaster (se01d == 3)
    df_filtered = df[(df['ent'] == 20) & (df['vlh08a'] == 1) & (df['se01d'] == 3)]
    
    # Compute average age over all filtered households
    avg_age_all = df_filtered['edad'].mean()
    
    # Filter households with age greater than the average
    df_filtered_gt = df_filtered[df_filtered['edad'] > avg_age_all]
    
    # Compute average age over the filtered subset
    avg_age_gt = df_filtered_gt['edad'].mean()
    
    return pd.DataFrame({"average_age": [avg_age_gt]})