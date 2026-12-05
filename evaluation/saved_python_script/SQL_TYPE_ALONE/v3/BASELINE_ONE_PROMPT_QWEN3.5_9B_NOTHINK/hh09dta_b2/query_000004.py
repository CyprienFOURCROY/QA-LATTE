import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is Yes (1)
    # The column is 'inr02a' in df_inr
    mask_dairy = df_inr['inr02a'] == 1.0
    df_filtered = df_inr[mask_dairy]

    # Get unique folios from the filtered data
    folios_dairy = df_filtered['folio'].unique()

    # Filter the portad table to get the state for these households
    # The column 'ent' in df_portad represents the State
    df_states = df_portad[df_portad['folio'].isin(folios_dairy)][['folio', 'ent']]

    # Count the occurrences of each state
    state_counts = df_states.groupby('ent').size().reset_index(name='count')

    # Sort by count descending and take the top one
    top_state = state_counts.sort_values('count', ascending=False).iloc[0]

    # Return as a DataFrame
    return pd.DataFrame({
        "state": [top_state['ent']],
        "count": [top_state['count']]
    })