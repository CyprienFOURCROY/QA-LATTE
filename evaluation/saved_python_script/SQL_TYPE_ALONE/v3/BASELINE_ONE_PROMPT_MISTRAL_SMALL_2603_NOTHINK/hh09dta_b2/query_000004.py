import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Filter households where dairy food was produced/sold in last 12 months (inr02a == 1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(dairy_producers, df_portad, on='folio')

    # Count households by state
    state_counts = merged['ent'].value_counts().reset_index()
    state_counts.columns = ['State', 'HouseholdCount']

    # Get the state with the highest count
    max_state = state_counts.loc[state_counts['HouseholdCount'].idxmax()]

    # Return as a DataFrame
    return pd.DataFrame({
        'State': [max_state['State']],
        'HouseholdCount': [max_state['HouseholdCount']]
    })