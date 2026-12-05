import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # 1. Merge the tables on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio', how='inner')

    # 2. Filter for households where "Feel safe at home?" (vlh04) is "Unsafe" (value 3)
    unsafe_households = merged_df[merged_df['vlh04'] == 3]

    # 3. Group by 'ent' (State) and count the households
    state_counts = unsafe_households.groupby('ent').size().reset_index(name='count')

    # 4. Filter for states with more than 5 such households
    filtered_counts = state_counts[state_counts['count'] > 5]

    # 5. Sort the results from the highest to the lowest number of households
    result = filtered_counts.sort_values(by='count', ascending=False)

    return result