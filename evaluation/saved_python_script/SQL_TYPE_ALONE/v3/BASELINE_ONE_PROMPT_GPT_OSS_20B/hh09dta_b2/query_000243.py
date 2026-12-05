import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_vlh[['folio', 'vlh04']], on='folio', how='inner')
    df = df.merge(df_se[['folio', 'se01a']], on='folio', how='inner')
    
    # Filter conditions: vlh04 in {3,4} and se01a == 1
    df_filtered = df[(df['vlh04'].isin([3, 4])) & (df['se01a'] == 1)]
    
    # Compute average age
    avg_age = df_filtered['edad'].mean()
    
    return pd.DataFrame({"average_age": [avg_age]})