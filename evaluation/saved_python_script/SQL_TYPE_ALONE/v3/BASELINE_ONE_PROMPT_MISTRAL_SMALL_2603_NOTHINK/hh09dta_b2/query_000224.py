import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge the two dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_vlh, on='folio', how='inner')

    # Filter households where 'Number of times robbed in HH' (vlh13) is greater than 0
    robbed_hh = merged_df[merged_df['vlh13'] > 0]

    # Group by 'ent' (State) and calculate the average of 'Number of times robbed in HH' (vlh13)
    avg_robbed_by_state = robbed_hh.groupby('ent')['vlh13'].mean().reset_index()

    # Sort by average in descending order and take the top 3
    top_3_states = avg_robbed_by_state.sort_values('vlh13', ascending=False).head(3)

    # Rename columns for clarity
    result = top_3_states.rename(columns={'ent': 'state', 'vlh13': 'average_times_robbed'})

    return result