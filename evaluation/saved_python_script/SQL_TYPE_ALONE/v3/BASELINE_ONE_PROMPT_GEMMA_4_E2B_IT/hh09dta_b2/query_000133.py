import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_nna = tables["ii_nna"]

    # Step 1: Merge the tables
    df_merged = pd.merge(df_portad, df_se, on='folio', how='inner')
    df_merged = pd.merge(df_merged, df_nna, on='folio', how='inner')

    # Step 2: Filter the data
    # Condition 1: Individual ID (ls) is "01"
    # Condition 2: Last 5 years HH: lost viv/neg natural disaster (se02da_1) is "Yes" (1)
    # Condition 3: HHM owns/shares non-ag business (nna01) is "Yes" (1)
    filtered_df = df_merged[
        (df_merged['ls'] == '01') &
        (df_merged['se02da_1'] == 1) &
        (df_merged['nna01'] == 1)
    ]

    # Step 3 & 4: Group by State (ent) and count, then find top 5
    state_counts = filtered_df.groupby('ent').size().reset_index(name='count')
    top_5_states = state_counts.sort_values(by='count', ascending=False).head(5)

    # Step 5: Calculate the average Age Interviewed (edad) for these top 5 states
    result_df = pd.merge(top_5_states, filtered_df[['edad', 'ent']], on='ent', how='left')
    result_df['average_edad'] = result_df.groupby('ent')['edad'].transform('mean')

    # Select required columns: State, Count, Average Age
    final_result = result_df[['ent', 'count', 'average_edad']]

    return final_result