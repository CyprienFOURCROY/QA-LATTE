import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]

    # Filter ii_portad for age >= 30
    df_portad_age = df_portad[df_portad['edad'] >= 30]
    
    # Get unique households from ii_portad based on age condition
    # We need to keep 'ent' (State) associated with the household
    df_portad_households = df_portad_age[['folio', 'ent']].drop_duplicates(subset=['folio']).dropna(subset=['ent'])

    # Filter ii_inr for fattening animals = No (3)
    df_inr_filtered = df_inr[df_inr['inr02j'] == 3]

    # Filter ii_vlh for wire/sting/grating/colter = No (3) AND lives in house = Yes (1)
    df_vlh_filtered = df_vlh[(df_vlh['vlh07a'] == 3) & (df_vlh['vlh02_1'] == 1)]

    # Merge household conditions
    df_household_conditions = df_inr_filtered.merge(df_vlh_filtered, on='folio', how='inner')

    # Merge with portad households to get State
    df_final = df_household_conditions.merge(df_portad_households, on='folio', how='inner')
    
    # Drop rows where ent is NaN after merge
    df_final = df_final.dropna(subset=['ent'])

    # Count households per State
    counts = df_final.groupby('ent').size()

    # Calculate average count
    avg_count = counts.mean()

    # Filter states where count > average
    states_above_avg = counts[counts > avg_count]

    # Sort by count descending and take top 5
    top_5_states = states_above_avg.sort_values(ascending=False).head(5)

    # Prepare result DataFrame
    result = top_5_states.reset_index()
    result.columns = ['state', 'count']
    result['state'] = result['state'].astype(int)

    return result