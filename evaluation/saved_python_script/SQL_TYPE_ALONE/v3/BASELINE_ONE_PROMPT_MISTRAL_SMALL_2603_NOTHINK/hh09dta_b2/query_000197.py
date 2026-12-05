import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    crh_filtered = df_crh[df_crh['crh02_1'] == 1.0]

    # Calculate average of "Value pesos total debts + interests" (crh04_2)
    avg_debt = crh_filtered['crh04_2'].mean()

    # Filter households with "Value pesos total debts + interests" greater than average
    high_debt = crh_filtered[crh_filtered['crh04_2'] > avg_debt]

    # Sort by "Value pesos total debts + interests" descending and take top 10
    top_10 = high_debt.sort_values('crh04_2', ascending=False).head(10)

    # Merge with ii_portad to get State information
    result = top_10.merge(df_portad, on='folio', how='left')

    # Select required columns and rename for clarity
    result = result[['folio', 'ent', 'crh04_2']].rename(
        columns={'folio': 'Household ID', 'ent': 'State', 'crh04_2': 'Value pesos total debts + interests'}
    )

    return result