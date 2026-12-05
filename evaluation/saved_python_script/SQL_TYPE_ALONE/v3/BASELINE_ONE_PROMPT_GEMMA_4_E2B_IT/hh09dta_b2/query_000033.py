import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Merge the tables on household ID and individual ID
    df = pd.merge(df_portad, df_ah, on=['folio', 'ls'])

    # Apply filtering conditions:
    # 1. "HHM owns living house?" is "Yes" (ah03a = 1)
    # 2. "Total debts + interests" is "Value" (crh04_1 = 1)
    # 3. "Value pesos total debts + interests" is greater than 5000 (crh04_2 > 5000)
    filtered_df = df[
        (df['ah03a'] == 1) &
        (df['crh04_1'] == 1) &
        (df['crh04_2'] > 5000)
    ]

    # Calculate the average 'edad' (Age Interviewed) grouped by 'ent' (State)
    avg_age_by_state = filtered_df.groupby('ent')['edad'].mean().reset_index()
    avg_age_by_state.rename(columns={'edad': 'average_age'}, inplace=True)

    # Sort by average age in descending order and select the top 5
    result = avg_age_by_state.sort_values(by='average_age', ascending=False).head(5)

    return result