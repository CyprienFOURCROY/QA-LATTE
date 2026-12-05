import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_hh = df_portad[df_portad['ent'] == 20.0]

    # Merge with credit/loans data
    merged = pd.merge(oaxaca_hh, df_crh, on='folio', how='inner')

    # Filter for households with credit/loans value and total debts > 0
    filtered = merged[
        (merged['crh02_1'] == 1.0) &
        (merged['crh04_2'] > 0.0)
    ]

    # Calculate average total debts + interests
    avg_debt = filtered['crh04_2'].mean()

    # Filter for households with debts > average
    result = filtered[filtered['crh04_2'] > avg_debt]

    # Sort by debts descending
    result = result.sort_values('crh04_2', ascending=False)

    # Select and rename columns
    output = result[['folio', 'crh04_2']].rename(columns={'folio': 'Household ID', 'crh04_2': 'Value pesos total debts + interests'})

    return output