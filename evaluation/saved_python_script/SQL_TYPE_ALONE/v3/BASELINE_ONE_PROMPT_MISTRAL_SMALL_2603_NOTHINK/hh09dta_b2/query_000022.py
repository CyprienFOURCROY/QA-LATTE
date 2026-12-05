import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Calculate average total debts + interests for Oaxaca households
    avg_debt = df_crh[df_crh['folio'].isin(oaxaca_households['folio'])]['crh04_2'].mean()

    # Filter households where "Last 5 years HH: lost total crop" is Yes or No
    # First, we need to join with ii_se to get this information
    df_se = tables["ii_se"]
    merged = oaxaca_households.merge(df_se, on='folio', how='inner')
    filtered = merged[merged['se01e'].isin([1.0, 3.0])]

    # Filter by total debts + interests > average
    crh_filtered = df_crh[df_crh['folio'].isin(filtered['folio'])]
    final = crh_filtered[crh_filtered['crh04_2'] > avg_debt]

    # Merge to get the "lost total crop" information
    result = final.merge(df_se[['folio', 'se01e']], on='folio', how='inner')

    # Select required columns
    output = result[['folio', 'crh04_2', 'se01e']].rename(columns={
        'folio': 'Household ID',
        'crh04_2': 'Value pesos total debts + interests',
        'se01e': 'Last 5 years HH: lost total crop'
    })

    return output