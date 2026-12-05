import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh_enriched"]
    df_crh = tables["ii_crh_enriched"]

    # Step 1: Filter ii_vlh_enriched for "Very safe" (1) or "Safe" (2)
    safe_vlh = df_vlh[df_vlh['vlh04'].isin([1, 2])].copy()

    # Step 2: Filter ii_crh_enriched for "Value" (1) in 'crh02_1'
    credit_debt_value = df_crh[df_crh['crh02_1'] == 1].copy()

    # Step 3: Merge the filtered datasets on 'folio'
    merged_df = pd.merge(safe_vlh, credit_debt_value, on='folio', how='inner')

    # Step 4: Merge with ii_portad to get the 'ent' (State)
    final_df = pd.merge(merged_df, df_portad[['folio', 'ent']], on='folio', how='inner')

    # Step 5: Calculate the average 'crh04_2' (Value pesos total debts + interests), ignoring missing values
    # We group by 'ent' and calculate the mean of 'crh04_2'
    avg_debts_by_state = final_df.groupby('ent')['crh04_2'].mean().sort_values(ascending=False)

    # Step 6: Select the top 5 states
    top_5_states = avg_debts_by_state.head(5)

    # Format the result as a DataFrame
    result_df = top_5_states.reset_index()
    result_df.columns = ['State', 'Average Value Pesos Total Debts + Interests']

    return result_df