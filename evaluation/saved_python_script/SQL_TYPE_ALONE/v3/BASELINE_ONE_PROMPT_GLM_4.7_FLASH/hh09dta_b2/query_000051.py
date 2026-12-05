import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables['ii_portad']
    inr = tables['ii_inr']
    ah = tables['ii_ah']

    # Filter conditions
    # 1. Result Interview is 20
    # 2. Last 12 months HHM produce/sell dairy food is Yes (1)
    # 3. HHM owns living house is Yes (1)
    df_p = portad[portad['rel'] == 20]
    df_i = inr[inr['inr02a'] == 1]
    df_a = ah[ah['ah03a'] == 1]

    # Merge tables on folio (Household ID)
    # First merge portad and inr
    df_pi = pd.merge(df_p, df_i, on='folio', how='inner')
    # Then merge with ah
    df_merged = pd.merge(df_pi, df_a, on='folio', how='inner')

    # Group by Household (folio) and State (ent) to calculate household-level statistics
    # Calculate average age of individuals in the household
    household_stats = df_merged.groupby(['ent', 'folio'])['edad'].mean().reset_index()
    household_stats.columns = ['ent', 'folio', 'average_age']

    # Calculate the number of households per state
    # We count unique folios per state
    household_count = household_stats.groupby('ent')['folio'].nunique().reset_index(name='count')

    # Calculate the average age per state
    state_avg_age = household_stats.groupby('ent')['average_age'].mean().reset_index(name='average_age')

    # Merge count and average age
    result = pd.merge(state_avg_age, household_count, on='ent')

    # Sort by average age in descending order
    result = result.sort_values('average_age', ascending=False)

    # Select top 5
    result = result.head(5)

    return result