import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_su = tables["ii_su"]
    
    # Merge tables on 'folio'
    df = df_portad.merge(df_in, on='folio').merge(df_su, on='folio')
    
    # Apply filters
    conditions = (
        (df['ent'] == 20) &          # Oaxaca
        (df['edad'] >= 40) &         # Age at least 40
        (df['inr02a'] == 1) &        # Yes for dairy food
        (df['su01'] == 1)            # Yes for using plot/land
    )
    filtered = df[conditions]
    
    # Deduplicate by household (folio)
    households = filtered.drop_duplicates(subset='folio')
    
    total_households = len(households)
    average_age = households['edad'].mean()
    average_fertilizer = households['su231'].mean()
    
    return pd.DataFrame({
        "total_households": [total_households],
        "average_age": [average_age],
        "average_chemical_fertilizer": [average_fertilizer]
    })