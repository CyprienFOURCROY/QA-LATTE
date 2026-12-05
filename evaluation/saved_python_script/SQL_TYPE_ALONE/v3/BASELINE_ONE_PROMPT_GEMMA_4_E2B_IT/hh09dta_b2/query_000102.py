import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Step 1: Merge the tables
    df = pd.merge(df_portad, df_crh, on='folio', how='inner')

    # Step 2: Apply initial filters
    # Filter 1: State is Oaxaca (ent = 20)
    # Filter 2: Last 12 months money owed credit/loans is "Value" (crh02_1 = 1.0)
    # Filter 3: Value pesos total debts + interests is greater than 0 (crh04_2 > 0)
    filtered_df = df[
        (df['ent'] == 20.0) &
        (df['crh02_1'] == 1.0) &
        (df['crh04_2'] > 0)
    ].copy()

    if filtered_df.empty:
        return pd.DataFrame({'folio': [], 'crh04_2': []})

    # Step 3: Calculate the average "Value pesos total debts + interests"
    avg_debt = filtered_df['crh04_2'].mean()

    # Step 4: Filter households whose "Value pesos total debts + interests" is greater than the average
    result_df = filtered_df[filtered_df['crh04_2'] > avg_debt]

    # Step 5: Sort the results from the highest to the lowest "Value pesos total debts + interests"
    result_df = result_df.sort_values(by='crh04_2', ascending=False)

    # Step 6: Select the required columns
    return result_df[['folio', 'crh04_2']]