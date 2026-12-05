import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # 1. Filter ii_in for households where "Last 12 months amount received pension?" (in01e_1) is "Value in pesos" (code 1)
    df_in_filtered = df_in[df_in['in01e_1'] == 1].copy()

    # 2. Join the filtered data with ii_portad on 'folio'
    df_merged = pd.merge(df_portad, df_in_filtered[['folio', 'in01e_1']], on='folio', how='inner')

    # 3. Calculate the average total "Last 12 months amount received pension" (in01e_1) grouped by State (ent)
    # Missing values (NaN) count as 0
    df_merged['pension_amount'] = df_merged['in01e_1'].fillna(0)

    average_pension_by_state = df_merged.groupby('ent')['pension_amount'].mean().reset_index()
    average_pension_by_state.rename(columns={'pension_amount': 'average_pension'}, inplace=True)

    # 4. Sort the results from the highest to the lowest average
    result = average_pension_by_state.sort_values(by='average_pension', ascending=False)

    return result