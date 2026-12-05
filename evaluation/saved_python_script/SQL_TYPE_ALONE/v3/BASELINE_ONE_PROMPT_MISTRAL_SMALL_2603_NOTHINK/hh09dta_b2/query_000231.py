import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns/shares non-ag business (nna01 == 1.0)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(nna_yes, df_portad, on='folio', how='inner')

    # Calculate average nna02 by state, ignoring missing values
    result = merged.groupby('ent')['nna02'].agg(['mean', 'count']).reset_index()
    result = result[result['mean'].notna() & (result['mean'] >= 0)]

    # Sort by mean descending and take top 5
    result = result.sort_values('mean', ascending=False).head(5)

    # Rename columns for clarity
    result = result.rename(columns={
        'ent': 'state',
        'mean': 'avg_nna02',
        'count': 'num_households'
    })

    # Select and order columns
    result = result[['state', 'avg_nna02', 'num_households']]

    return result