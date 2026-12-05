import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_su = tables["ii_su"]

    # Filter households whose "Last 12 months HHM produce/sell dairy food" is "Yes" and whose "State" is "Oaxaca" and whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    filtered_df = df_portad[(df_portad['ent'] == 20) & (df_in['inr02a'] == 1) & (df_su['su01'] == 1)]

    # Group by "State" and count the number of households
    state_counts = filtered_df['ent'].value_counts().reset_index()
    state_counts.columns = ['State', 'Count']

    # Filter households with a recorded "Expense in chemical fertilizer"
    filtered_df_with_expense = filtered_df[~df_su['su231'].isnull()]

    # Group by "State" and count the number of households with a recorded "Expense in chemical fertilizer"
    state_expense_counts = filtered_df_with_expense['ent'].value_counts().reset_index()
    state_expense_counts.columns = ['State', 'Count_with_expense']

    # Merge the two DataFrames
    result = pd.merge(state_counts, state_expense_counts, on='State', how='left')

    # Fill NaN values with 0
    result['Count_with_expense'] = result['Count_with_expense'].fillna(0).astype(int)

    return result