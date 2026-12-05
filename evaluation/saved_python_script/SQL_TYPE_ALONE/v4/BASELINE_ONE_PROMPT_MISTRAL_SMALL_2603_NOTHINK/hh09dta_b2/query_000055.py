import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households where "How much money has the household paid in the last 12 months" is "Value"
    # This corresponds to crh03_1 == 1
    paid_value = df_crh[df_crh['crh03_1'] == 1.0]

    # Filter households where "Last 12 months HHM produce/sell furniture" is "No"
    # This corresponds to inr02g == 3.0
    no_furniture = df_inr[df_inr['inr02g'] == 3.0]

    # Merge the two filtered dataframes on 'folio'
    merged = pd.merge(paid_value, no_furniture, on='folio')

    # Merge with portad to get state information
    merged = pd.merge(merged, df_portad, on='folio')

    # Group by state and count households
    state_counts = merged.groupby('ent').size().reset_index(name='count')

    # Calculate average count across states
    avg_count = state_counts['count'].mean()

    # Filter states with count > average
    filtered_states = state_counts[state_counts['count'] > avg_count]

    # Sort by count descending
    result = filtered_states.sort_values('count', ascending=False)

    return result