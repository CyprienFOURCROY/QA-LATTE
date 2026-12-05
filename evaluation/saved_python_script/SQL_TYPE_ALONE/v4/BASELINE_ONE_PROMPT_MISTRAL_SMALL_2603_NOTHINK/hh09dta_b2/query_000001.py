import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_crh = tables["ii_crh"]

    # Filter households where honey production/sale is "Yes" (inr02i == 1)
    honey_producers = df_inr[df_inr['inr02i'] == 1.0]

    # Filter households where total debts + interests is "Value" (crh04_1 == 1)
    debt_interest_value = df_crh[df_crh['crh04_1'] == 1.0]

    # Merge the filtered dataframes on 'folio'
    merged = pd.merge(honey_producers, debt_interest_value, on='folio', how='inner')

    # Merge with portad to get state information
    merged = pd.merge(merged, df_portad, on='folio', how='inner')

    # Calculate average 'crh04_2' (Value pesos total debts + interests) by state
    result = merged.groupby('ent')['crh04_2'].mean().reset_index()

    # Sort by average debt in descending order and take top 5
    result = result.sort_values('crh04_2', ascending=False).head(5)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Debt']

    return result