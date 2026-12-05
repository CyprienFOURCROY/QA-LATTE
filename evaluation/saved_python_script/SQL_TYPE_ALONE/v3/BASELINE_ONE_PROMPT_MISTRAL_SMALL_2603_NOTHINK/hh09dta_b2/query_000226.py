import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_nna = tables["ii_nna"]

    # Filter households where Liconsa Milk is "Yes" (1) and HHM owns/shares non-ag business is "Yes" (1)
    filtered_hh = df_in[df_in['in03a'] == 1.0].merge(df_nna[df_nna['nna01'] == 1.0], on='folio', how='inner')

    # Merge with portad to get state information
    merged = filtered_hh.merge(df_portad, on='folio', how='inner')

    # Calculate average nna02 by state, ignoring NaN values
    state_stats = merged.groupby('ent')['nna02'].agg(['mean', 'count']).reset_index()
    state_stats = state_stats[state_stats['count'] > 0]  # Only states with at least one valid nna02

    # Filter states where average nna02 > 0.5
    filtered_stats = state_stats[state_stats['mean'] > 0.5]

    # Sort by mean descending and take top 2
    top2 = filtered_stats.sort_values('mean', ascending=False).head(2)

    # Prepare result DataFrame
    result = top2[['ent', 'mean', 'count']].rename(columns={
        'ent': 'State',
        'mean': 'Average_nna02',
        'count': 'Number_of_Households'
    })

    return result