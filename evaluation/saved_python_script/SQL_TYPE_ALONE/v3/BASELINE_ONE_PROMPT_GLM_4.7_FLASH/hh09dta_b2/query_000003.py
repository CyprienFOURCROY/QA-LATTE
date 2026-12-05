import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]

    # Filter ii_nna: HHM owns/shares non-ag business is Yes (1)
    # Filter ii_inr: Last 12 months HHM produce/sell dairy food is Yes (1)
    # Note: Schema indicates 1: Yes, 2: No for nna01. 1: Yes, 3: No for inr02a.
    df_nna_filtered = df_nna[df_nna['nna01'] == 1]
    df_inr_filtered = df_inr[df_inr['inr02a'] == 1]

    # Find common households (folios) that satisfy both conditions
    # Using inner merge to get the intersection of folios
    common_households = pd.merge(df_nna_filtered, df_inr_filtered, on='folio', how='inner')
    target_folios = common_households['folio'].unique()

    # Filter ii_portad for these households to get age and state data
    target_data = df_portad[df_portad['folio'].isin(target_folios)]

    # Calculate the average age of these households
    # We average the 'edad' (Age Interviewed) of all individuals in these households
    overall_avg_age = target_data['edad'].mean()

    # Group by State (ent) and calculate average age
    state_avg_age = target_data.groupby('ent')['edad'].mean().reset_index()
    state_avg_age.columns = ['ent', 'average_age']

    # Filter states where average age > overall average age
    top_states = state_avg_age[state_avg_age['average_age'] > overall_avg_age]

    # Sort by average age descending and take top 10
    top_states = top_states.sort_values('average_age', ascending=False).head(10)

    return top_states