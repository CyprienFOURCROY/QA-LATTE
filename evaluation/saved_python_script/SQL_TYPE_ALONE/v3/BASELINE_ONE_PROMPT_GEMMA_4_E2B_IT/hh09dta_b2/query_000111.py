import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in_enriched = tables["ii_in_enriched"]
    df_in = tables["ii_in"]

    # 1. Identify households where "Last 5 years HH: disease/accident/hospital HHM?" is "Yes" (se01b == 1)
    df_filtered_se = df_in_enriched[df_in_enriched['se01b'] == 1]

    # 2. Join with ii_portad to get the State ('ent')
    df_merged = pd.merge(df_filtered_se, df_portad, on='folio', how='inner')

    # 3. Join with ii_in to get the amount received directly Other Government Program (in02a10)
    df_final = pd.merge(df_merged, df_in, on='folio', how='inner')

    # 4. Group by State ('ent') and calculate the average of 'Amount received directly Other Government Program' (in02a10)
    average_income_by_state = df_final.groupby('ent')['in02a10'].mean().reset_index()
    average_income_by_state.rename(columns={'in02a10': 'average_other_gov_program_income'}, inplace=True)

    # 5. Filter for averages greater than 1000
    result = average_income_by_state[average_income_by_state['average_other_gov_program_income'] > 1000]

    return result