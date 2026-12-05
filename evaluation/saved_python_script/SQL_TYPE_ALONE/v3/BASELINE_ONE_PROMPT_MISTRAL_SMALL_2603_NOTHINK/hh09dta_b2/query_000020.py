import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Calculate average amount received directly Other Government Program (in02a10)
    avg_other_gov = df_in['in02a10'].replace([np.nan], [0]).mean()

    # Filter households where HHM owns/shares non-ag business (nna01 == 1)
    nna_yes = df_nna[df_nna['nna01'] == 1]

    # Merge with ii_in to get in02a10 values
    merged = pd.merge(nna_yes, df_in, on='folio', how='inner')

    # Calculate total amount received directly Other Government Program per household
    merged['total_other_gov'] = merged['in02a10'].replace([np.nan], [0])

    # Filter households with total > average
    filtered = merged[merged['total_other_gov'] > avg_other_gov]

    # Sort by total_other_gov descending and take top 10
    top_10 = filtered.sort_values('total_other_gov', ascending=False).head(10)

    # Merge with ii_portad to get all recorded information
    result = pd.merge(top_10, df_portad, on='folio', how='left')

    # Select all columns from all tables
    cols_portad = ['edad', 'ent', 'folio', 'ls', 'rel']
    cols_in = [col for col in df_in.columns if col != 'folio']
    cols_nna = ['nna01', 'nna02']

    result = result[cols_portad + cols_in + cols_nna]

    return result