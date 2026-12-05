import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]

    # Filter households where "Borrowed helped HH events" is "Borrowed" (se05_1a == 1)
    borrowed_households = df_se[df_se['se05_1a'] == 1]['folio'].unique()

    # Filter households where "Value electronic device?" is "Yes" (ah04e_1 == 1)
    electronic_device_households = df_ah[df_ah['ah04e_1'] == 1]['folio'].unique()

    # Intersection of households that meet both conditions
    valid_households = set(borrowed_households) & set(electronic_device_households)

    # Merge with portad to get state information
    df_portad_valid = df_portad[df_portad['folio'].isin(valid_households)]
    df_ah_valid = df_ah[df_ah['folio'].isin(valid_households)]

    # Merge to get state and electronic device value
    merged = pd.merge(df_portad_valid, df_ah_valid, on=['folio', 'ls'])

    # Calculate average electronic device value by state
    state_avg = merged.groupby('ent')['ah04e_2'].mean().reset_index()
    overall_avg = state_avg['ah04e_2'].mean()

    # Filter states where average is greater than overall average
    filtered_states = state_avg[state_avg['ah04e_2'] > overall_avg]

    # Sort by average value descending
    result = filtered_states.sort_values('ah04e_2', ascending=False)

    return result[['ent', 'ah04e_2']].rename(columns={'ah04e_2': 'avg_value_electronic_device'})