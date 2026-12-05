import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households where "Whose diseased?" is "The respondent" (se03ba_1 == 1)
    # and "Last 12 months number non-ag business owned/shared" is at least 1 (nna02 >= 1)
    # First, merge df_se and df_nna on 'folio'
    merged_se_nna = pd.merge(df_se, df_nna, on='folio', how='inner')
    filtered_hh = merged_se_nna[
        (merged_se_nna['se03ba_1'] == 1) &
        (merged_se_nna['nna02'] >= 1)
    ]['folio'].unique()

    # Filter df_ah for these households
    filtered_ah = df_ah[df_ah['folio'].isin(filtered_hh)]

    # Filter df_portad for these households to get state information
    filtered_portad = df_portad[df_portad['folio'].isin(filtered_hh)]

    # Merge filtered_ah with filtered_portad on 'folio'
    merged_ah_portad = pd.merge(filtered_ah, filtered_portad, on='folio', how='inner')

    # Calculate average 'Value wash machine/stove' (ah04f_2) by state, ignoring NaN
    # Only consider states where the average is > 5000
    avg_by_state = merged_ah_portad.groupby('ent')['ah04f_2'].mean().reset_index()
    avg_by_state = avg_by_state[avg_by_state['ah04f_2'] > 5000]

    # Sort by average value descending and take top 5
    top5_states = avg_by_state.nlargest(5, 'ah04f_2')

    # Count number of households per state in the filtered set
    count_by_state = merged_ah_portad['ent'].value_counts().reset_index()
    count_by_state.columns = ['ent', 'household_count']

    # Merge counts with averages
    result = pd.merge(top5_states, count_by_state, on='ent', how='left')

    # Rename columns for clarity
    result = result.rename(columns={
        'ent': 'state',
        'ah04f_2': 'average_value_wash_machine_stove'
    })

    # Select and order columns
    result = result[['state', 'average_value_wash_machine_stove', 'household_count']]

    return result