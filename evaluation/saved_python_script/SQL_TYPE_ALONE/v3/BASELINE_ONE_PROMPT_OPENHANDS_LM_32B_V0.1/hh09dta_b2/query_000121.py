import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Merge the tables on 'folio' and 'ls'
    merged_df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])
    merged_df = pd.merge(merged_df, df_crh, on=['folio', 'ls'])

    # Filter households that own a motor vehicle and have incurred debts in the last 12 months
    filtered_df = merged_df[(merged_df['ah03d'] == 1) & (merged_df['crh02_1'] == 1)]

    # Calculate the average debt per state
    avg_debt_by_state = filtered_df.groupby('ent')['crh02_2'].mean().reset_index()

    # Filter states where the average debt is greater than 5000
    avg_debt_by_state = avg_debt_by_state[avg_debt_by_state['crh02_2'] > 5000]

    # Sort by average debt in descending order and get the top 5
    top_5_states = avg_debt_by_state.sort_values(by='crh02_2', ascending=False).head(5)

    return top_5_states