import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # 1. Merge ii_ah and ii_in on 'folio'
    df_merged = pd.merge(df_ah, df_in, on='folio', how='inner')

    # 2. Filter households:
    # Condition 1: "HHM owns motor vehicle?" is "No" (ah03d = 3)
    # Condition 2: "Amount received directly Other Government Program" (in02a10) is greater than 0
    
    # Ensure ah03d is treated as integer/float for comparison (it's float32)
    condition_vehicle = (df_merged['ah03d'] == 3)
    condition_income = (df_merged['in02a10'] > 0)
    
    df_filtered = df_merged[condition_vehicle & condition_income].copy()

    # 3. Merge with ii_portad to get 'edad' and 'ent'
    df_result = pd.merge(df_filtered, df_portad[['folio', 'edad', 'ent']], on='folio', how='inner')

    # 4. Group by 'ent' (State) and calculate statistics
    state_stats = df_result.groupby('ent').agg(
        count=('folio', 'size'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # 5. Determine the minimum count (N_min)
    min_count = state_stats['count'].min()

    # 6. Filter states where count >= N_min
    state_stats_filtered = state_stats[state_stats['count'] >= min_count]

    # 7. Sort by average age descending and select the top 5
    top_5_states = state_stats_filtered.sort_values(by='avg_age', ascending=False).head(5)

    # Format the output
    result = top_5_states[['ent', 'avg_age', 'count']]
    
    return result