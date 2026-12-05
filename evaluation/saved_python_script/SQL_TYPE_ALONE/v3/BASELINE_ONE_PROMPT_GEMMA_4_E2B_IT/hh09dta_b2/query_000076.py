import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # 1. Merge ii_portad and ii_ah on 'folio'
    df_merged = pd.merge(df_portad, df_ah, on='folio', how='inner')

    # 2. Identify households with a recorded "HHM owns living house?" (ah03a == 1)
    df_house_owners = df_merged[df_merged['ah03a'] == 1].copy()

    # 3. Group by State ('ent') and calculate metrics
    # We need:
    # a) Count of households with living houses (ah03a=1)
    # b) Total number of households in that state
    # c) Average Age Interviewed (edad)

    # Calculate total households per state from ii_portad
    df_portad_counts = df_portad.groupby('ent').size().reset_index(name='total_households')

    # Calculate metrics for households with living houses
    df_house_owners_metrics = df_house_owners.groupby('ent').agg(
        households_with_living_house=('folio', 'count'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Merge counts and metrics
    df_results = pd.merge(df_portad_counts, df_house_owners_metrics, on='ent', how='left')

    # 4. Filter by minimum household count (at least 5 households with living houses)
    df_filtered = df_results[df_results['households_with_living_house'] >= 5].copy()

    # 5. Sort by the number of households with living houses (descending)
    df_sorted = df_filtered.sort_values(by='households_with_living_house', ascending=False)

    # 6. Select the top 5
    df_final = df_sorted.head(5)

    # Select and rename columns for final output
    result = df_final[[
        'ent',
        'households_with_living_house',
        'total_households',
        'avg_age'
    ]].rename(columns={
        'ent': 'State',
        'households_with_living_house': 'Households_with_Living_House',
        'total_households': 'Total_Households',
        'avg_age': 'Average_Age_Interviewed'
    })

    return result