import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # 1. Filter ii_in for households where "Amount received directly Other Government Program" (in02a10) is greater than 0.
    df_in_filtered = df_in[df_in['in02a10'] > 0].copy()

    # 2. Merge the filtered data with ii_portad on 'folio'.
    df_merged = pd.merge(df_in_filtered[['folio', 'in02a10']], df_portad[['folio', 'ent']], on='folio', how='inner')

    # 3. Group by 'ent' (State) and calculate the average of 'in02a10'.
    avg_inr_by_state = df_merged.groupby('ent')['in02a10'].mean().reset_index()
    avg_inr_by_state.rename(columns={'in02a10': 'average_other_gov_program'}, inplace=True)

    # 4. Identify the top 5 states with the highest averages.
    top_5_states = avg_inr_by_state.sort_values(by='average_other_gov_program', ascending=False).head(5)

    return top_5_states