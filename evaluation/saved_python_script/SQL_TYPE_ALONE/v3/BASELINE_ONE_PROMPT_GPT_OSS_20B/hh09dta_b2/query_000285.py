import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_vlh = tables["ii_vlh"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_se, on='folio').merge(df_vlh, on='folio')
    
    # Apply filters
    filtered = df[
        (df['ent'] == 20) &          # Oaxaca
        (df['se01d'] == 1) &         # Lost viv/neg natural disaster = Yes
        (df['vlh04'] == 4)           # Very unsafe
    ]
    
    avg_age = filtered['edad'].mean()
    household_count = filtered['folio'].nunique()
    
    return pd.DataFrame(
        {"average_age": [avg_age], "household_count": [household_count]}
    )