import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Merge tables on folio
    df = pd.merge(df_crh, df_nna, on='folio', how='inner')

    # Filter for the comparison group: Total debts + interests is "Value" (1) and HHM owns/shares non-ag business is "No" (2)
    # We ignore missing values for the average calculation
    comparison_mask = (df['crh04_1'] == 1) & (df['nna01'] == 2)
    avg_debts = df.loc[comparison_mask, 'crh04_2'].mean()

    # Filter for the target group: Total debts + interests is "Value" (1) and HHM owns/shares non-ag business is "Yes" (1)
    target_mask = (df['crh04_1'] == 1) & (df['nna01'] == 1)

    # Apply the condition: Value pesos total debts + interests > average
    final_mask = target_mask & (df['crh04_2'] > avg_debts)

    # Select required columns and rename them
    result = df[final_mask][['folio', 'crh04_2', 'nna01']].copy()
    result.columns = ['Household ID', 'Value pesos total debts + interests', 'HHM owns/shares non-ag business']

    return result