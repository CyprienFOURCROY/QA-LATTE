import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_inr = tables["ii_inr"]

    # Filter households where crafts are produced/sold (inr02f == 1)
    crafts_producers = df_inr[df_inr['inr02f'] == 1.0]

    # Merge with nna table to get non-ag business info
    merged = crafts_producers.merge(df_nna, on='folio', how='inner')

    # Filter where nna02 > 0
    filtered = merged[merged['nna02'] > 0]

    # Merge with portad to get state info
    final_merged = filtered.merge(df_portad, on='folio', how='inner')

    # Group by state and calculate average nna02 and count
    grouped = final_merged.groupby('ent').agg(
        avg_nna02=('nna02', 'mean'),
        count=('nna02', 'size')
    ).reset_index()

    # Filter groups where average nna02 > 1
    result = grouped[grouped['avg_nna02'] > 1]

    # Sort by avg_nna02 descending
    result = result.sort_values('avg_nna02', ascending=False)

    # Rename columns for clarity
    result = result.rename(columns={
        'ent': 'State',
        'avg_nna02': 'average_Last_12_months_number_non_ag_business',
        'count': 'number_of_households'
    })

    # Select and order columns
    result = result[['State', 'average_Last_12_months_number_non_ag_business', 'number_of_households']]

    return result