import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households where "Parcels/Owned Land" (su021) is "Yes" (value 1)
    # su021 values: 1: Yes, 3: No
    mask_owned_land = df_su['su021'] == 1.0
    df_su_filtered = df_su[mask_owned_land]

    # Merge with portad to get 'ent' (State)
    # Merge on 'folio'
    df_merged = df_su_filtered.merge(df_portad[['folio', 'ent']], on='folio', how='inner')

    # Merge with crh to get 'crh04_2' (Value pesos total debts + interests)
    # Merge on 'folio'
    df_final = df_merged.merge(df_crh[['folio', 'crh04_2']], on='folio', how='inner')

    # Filter out missing values for 'crh04_2'
    df_final = df_final.dropna(subset=['crh04_2'])

    # Group by 'ent' (State)
    grouped = df_final.groupby('ent')

    # Calculate average 'crh04_2' and count for each state
    results = grouped.agg(
        avg_debts=('crh04_2', 'mean'),
        count_households=('crh04_2', 'count')
    ).reset_index()

    # Filter states where average debts > 5000
    results_filtered = results[results['avg_debts'] > 5000]

    # Sort by average debts descending and take top 5
    results_top5 = results_filtered.sort_values(by='avg_debts', ascending=False).head(5)

    # Rename columns to match expected output format if necessary, but question asks for:
    # "Which 5 values of State", "average", "number of these households"
    # We will return a DataFrame with columns: 'State', 'average_debts', 'count_households'
    # Note: 'ent' is the state code. The question asks for "values of State", which could mean the code or the name.
    # Given the schema provides codes and the enriched text provides names, but the code column is 'ent',
    # and usually in such benchmarks, returning the key column value is standard unless specified otherwise.
    # However, the question says "Which 5 values of State", implying the identifier.
    # Let's keep 'ent' as the state identifier.

    # Reorder columns to be logical: State, average, count
    results_top5 = results_top5[['ent', 'avg_debts', 'count_households']]
    results_top5.columns = ['State', 'average_debts', 'count_households']

    return results_top5