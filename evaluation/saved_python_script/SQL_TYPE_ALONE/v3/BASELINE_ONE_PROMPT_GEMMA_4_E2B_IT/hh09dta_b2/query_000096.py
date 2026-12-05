import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # 1. Identify households where "Feel safe at home?" (vlh04) is 'Unsafe' (3) or 'Very unsafe' (4)
    unsafe_households = df_vlh[df_vlh['vlh04'].isin([3, 4])]['folio'].unique()

    if len(unsafe_households) == 0:
        return pd.DataFrame()

    # 2. Filter ii_portad for these households
    df_filtered = df_portad[df_portad['folio'].isin(unsafe_households)].copy()

    if df_filtered.empty:
        return pd.DataFrame()

    # 3. Group by State ('ent') and calculate average age and count
    results = df_filtered.groupby('ent')['edad'].agg(
        average_age='mean',
        count='count'
    ).reset_index()

    # 4. Filter for states with at least 20 households
    filtered_results = results[results['count'] >= 20]

    # 5. Sort by average age and select the top 5
    top_5_states = filtered_results.sort_values(by='average_age', ascending=False).head(5)

    # Prepare the final output format
    output = top_5_states[['ent', 'average_age', 'count']]
    
    return output