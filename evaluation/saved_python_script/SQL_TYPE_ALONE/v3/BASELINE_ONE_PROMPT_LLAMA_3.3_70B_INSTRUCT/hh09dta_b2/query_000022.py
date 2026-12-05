import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_se = tables["ii_se"]

    # Filter households from Oaxaca
    df_oaxaca = df_portad[df_portad['ent'] == 20.0]

    # Compute average "Value pesos total debts + interests" for Oaxaca households
    avg_debts = df_oaxaca.merge(df_su, on='folio', how='inner')['crh04_2'].mean(skipna=True)

    # Filter households from Oaxaca with "Last 5 years HH: lost total crop" is "Yes" or "No"
    df_oaxaca_lost_crop = df_se[(df_se['se01e'] == 1.0) | (df_se['se01e'] == 3.0)]

    # Merge with su table to get "Value pesos total debts + interests"
    df_oaxaca_lost_crop = df_oaxaca_lost_crop.merge(df_su, on='folio', how='inner')

    # Filter households with "Value pesos total debts + interests" greater than average
    df_result = df_oaxaca_lost_crop[(df_oaxaca_lost_crop['crh04_2'] > avg_debts) & (df_oaxaca_lost_crop['folio'].isin(df_oaxaca['folio']))]

    # Select required columns
    df_result = df_result[['folio', 'crh04_2', 'se01e']]

    # Map "Last 5 years HH: lost total crop" values to "Yes" or "No"
    df_result['se01e'] = df_result['se01e'].map({1.0: 'Yes', 3.0: 'No'})

    return df_result