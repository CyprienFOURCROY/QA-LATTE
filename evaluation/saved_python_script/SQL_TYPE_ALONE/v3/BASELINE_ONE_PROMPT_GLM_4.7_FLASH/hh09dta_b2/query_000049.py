import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_nna = tables['ii_nna']
    df_portad = tables['ii_portad']

    # Filter households where HHM owns/shares non-ag business (nna01 == 1)
    df_filtered = df_nna[df_nna['nna01'] == 1]

    # Merge with portad to get age and state
    df_merged = df_filtered.merge(df_portad, on='folio', how='inner')

    # Group by state and calculate average age
    result = df_merged.groupby('ent')['edad'].mean()

    # Convert to DataFrame
    df_result = result.reset_index()
    df_result.columns = ['ent', 'average_age']

    return df_result