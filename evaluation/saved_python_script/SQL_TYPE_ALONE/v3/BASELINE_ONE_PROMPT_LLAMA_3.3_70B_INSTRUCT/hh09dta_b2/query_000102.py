import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households whose "State" is "Oaxaca"
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Merge with ii_crh table
    merged_df = pd.merge(oaxaca_households, df_crh, on='folio')

    # Filter households whose "Last 12 months money owed credit/loans" is "Value" and whose "Value pesos total debts + interests" is greater than 0
    filtered_df = merged_df[(merged_df['crh02_1'] == 1) & (merged_df['crh04_2'] > 0)]

    # Calculate average "Value pesos total debts + interests"
    avg_debts = filtered_df['crh04_2'].mean()

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    result_df = filtered_df[filtered_df['crh04_2'] > avg_debts]

    # Sort by "Value pesos total debts + interests" in descending order
    result_df = result_df.sort_values(by='crh04_2', ascending=False)

    # Select only "Household ID" and "Value pesos total debts + interests" columns
    result_df = result_df[['folio', 'crh04_2']]

    return result_df