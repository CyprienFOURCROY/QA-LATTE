import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # 1. Filter ii_inr for households where 'Last 12 months HHM produce/sell dairy food' (inr02a) is 'Yes' (1)
    df_dairy_producers = df_inr[df_inr['inr02a'] == 1]

    # 2. Merge the filtered data with ii_portad on 'folio'
    df_merged = pd.merge(df_portad, df_dairy_producers, on='folio', how='inner')

    # 3. Group by 'ent' (State) and count the number of households
    state_counts = df_merged.groupby('ent').size().reset_index(name='count')

    # 4. Find the state with the highest count
    if state_counts.empty:
        return pd.DataFrame({"State": [], "count": []})

    max_count = state_counts['count'].max()
    
    # Filter for states that match the maximum count
    result = state_counts[state_counts['count'] == max_count]
    
    return result