import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract the necessary tables
    df_vlh = tables["ii_vlh"]
    df_portad = tables["ii_portad"]

    # Filter for households where 'vlh04' is 'Unsafe' (value 3)
    # Metadata: vlh04: 1: Very safe, 2: Safe, 3: Unsafe, 4: Very unsafe
    unsafe_df = df_vlh[df_vlh['vlh04'] == 3]

    # Merge with portad to get the State (ent) information
    # We need the folio to link the tables
    merged_df = unsafe_df.merge(df_portad[['folio', 'ent']], on='folio', how='inner')

    # Group by State (ent) and count the number of households
    state_counts = merged_df.groupby('ent').size().reset_index(name='count')

    # Filter for states with more than 5 households
    state_counts = state_counts[state_counts['count'] > 5]

    # Sort by count in descending order
    state_counts = state_counts.sort_values(by='count', ascending=False)

    return state_counts