import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]

    # Filter households where HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    nna_yes = df_nna[df_nna['nna01'] == 1.0]

    # Filter individuals where Last 12 months HHM produce/sell dairy food is "Yes" (inr02a == 1)
    inr_dairy_yes = df_inr[df_inr['inr02a'] == 1.0]

    # Merge to get households that meet both conditions
    merged = pd.merge(nna_yes, inr_dairy_yes, on=['folio', 'ls'], how='inner')

    # Merge with portad to get age and state information
    merged = pd.merge(merged, df_portad, on=['folio', 'ls'], how='inner')

    # Calculate overall average age for these households
    overall_avg_age = merged['edad'].mean()

    # Filter states where average age > overall_avg_age
    state_avg = merged.groupby('ent')['edad'].mean().reset_index()
    filtered_states = state_avg[state_avg['edad'] > overall_avg_age]

    # Get top 10 states with highest average age
    top_10_states = filtered_states.nlargest(10, 'edad')

    # Return the result
    return top_10_states[['ent', 'edad']].rename(columns={'ent': 'state', 'edad': 'average_age'})