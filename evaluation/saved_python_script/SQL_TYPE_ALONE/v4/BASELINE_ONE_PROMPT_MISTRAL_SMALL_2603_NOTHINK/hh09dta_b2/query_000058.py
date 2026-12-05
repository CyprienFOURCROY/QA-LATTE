import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]

    # Filter households with Parcels/Owned Land = Yes and House security system = Yes
    parcels_owned = df_vlh[df_vlh['vlh021'] == 1.0]
    security_system = df_vlh[df_vlh['vlh07c'] == 1.0]
    merged = pd.merge(parcels_owned, security_system, on='folio', how='inner')
    filtered_folios = merged['folio'].unique()

    # Filter crh table for these folios and valid crh04_2 values
    crh_filtered = df_crh[df_crh['folio'].isin(filtered_folios)]
    crh_filtered = crh_filtered[crh_filtered['crh04_2'].notna()]

    # Calculate average of crh04_2
    avg_debt = crh_filtered['crh04_2'].mean()

    # Filter households with crh04_2 >= avg_debt
    above_avg = crh_filtered[crh_filtered['crh04_2'] >= avg_debt]

    # Get top 10 by crh04_2
    top_10 = above_avg.nlargest(10, 'crh04_2')

    # Merge with portad to get edad, and with vlh to get vlh07c (house security system)
    result = pd.merge(top_10, df_portad, on='folio', how='left')
    result = pd.merge(result, df_vlh[['folio', 'vlh07c']], on='folio', how='left')

    # Rename columns for clarity
    result = result.rename(columns={
        'folio': 'Household ID',
        'vlh021': 'Parcels/Owned Land',
        'vlh07c': 'House security system',
        'in01c_1': 'Last 12 months amount received firing liquidation?',
        'crh04_2': 'Value pesos total debts + interests'
    })

    # Select required columns
    final_result = result[[
        'Household ID',
        'Parcels/Owned Land',
        'House security system',
        'Last 12 months amount received firing liquidation?',
        'Value pesos total debts + interests'
    ]]

    return final_result