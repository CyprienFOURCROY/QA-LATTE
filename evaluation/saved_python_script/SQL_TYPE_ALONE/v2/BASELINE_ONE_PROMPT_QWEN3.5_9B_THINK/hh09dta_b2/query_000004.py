import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter ii_ah based on conditions:
    # 1. HHM owns domestic appliance? (ah03g) == 1
    # 2. Value domestic appliance? (ah04g_1) == 1
    # 3. Value domestic appliance (ah04g_2) > 0
    df_ah_filtered = df_ah[
        (df_ah['ah03g'] == 1) & 
        (df_ah['ah04g_1'] == 1) & 
        (df_ah['ah04g_2'] > 0)
    ]

    # Filter ii_nna based on conditions:
    # 1. HHM owns/shares non-ag business (nna01) == 1
    df_nna_filtered = df_nna[df_nna['nna01'] == 1]

    # Merge ii_ah and ii_nna on 'folio'
    df_merged = df_ah_filtered.merge(df_nna_filtered, on='folio', how='inner')

    # Merge with ii_portad to get 'ent' (State)
    df_final = df_merged.merge(df_portad, on='folio', how='inner')

    # Group by State ('ent') and calculate average of 'ah04g_2'
    state_avg = df_final.groupby('ent')['ah04g_2'].mean().reset_index()
    state_avg.columns = ['ent', 'avg_value']

    # Calculate the average of these state averages
    overall_avg = state_avg['avg_value'].mean()

    # Filter states where their average is greater than the overall average
    filtered_states = state_avg[state_avg['avg_value'] > overall_avg]

    # Sort by average descending
    filtered_states = filtered_states.sort_values(by='avg_value', ascending=False)

    # Rename columns for clarity
    result = filtered_states.rename(columns={'ent': 'State', 'avg_value': 'average_value'})

    return result