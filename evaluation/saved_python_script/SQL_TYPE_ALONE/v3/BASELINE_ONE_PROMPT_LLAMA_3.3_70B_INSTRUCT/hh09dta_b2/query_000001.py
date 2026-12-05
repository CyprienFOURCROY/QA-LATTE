import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Merge the dataframes on 'folio'
    merged_df = pd.merge(df_portad, df_crh, on='folio')
    merged_df = pd.merge(merged_df, df_su, on='folio')

    # Filter the households whose "Parcels/Owned Land" is "Yes"
    filtered_df = merged_df[merged_df['su021'] == 1.0]

    # Group by 'ent' and calculate the average "Value pesos total debts + interests"
    avg_debts = filtered_df.groupby('ent')['crh04_2'].mean().reset_index()

    # Filter the states with average debts greater than 5000
    filtered_avg_debts = avg_debts[avg_debts['crh04_2'] > 5000]

    # Sort the states by average debts in descending order and get the top 5
    top_5_states = filtered_avg_debts.sort_values(by='crh04_2', ascending=False).head(5)

    # Merge the top 5 states with the original dataframe to get the count of households
    top_5_states = pd.merge(top_5_states, filtered_df.groupby('ent').size().reset_index(name='count'), on='ent')

    return top_5_states[['ent', 'crh04_2', 'count']]