import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households where "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Note: nna01 is float32, so we check for 1.0
    households_with_non_ag = df_nna[df_nna['nna01'] == 1.0]

    # Calculate the average "Value pesos total debts + interests" (crh04_2) for these households
    # Ignoring missing values (NaN)
    avg_debts = households_with_non_ag['crh04_2'].mean()

    # Filter households where "Last 12 months HHM produce/sell meat" is "Yes"
    # inr02c is float32, 1 means Yes
    households_selling_meat = df_inr[df_inr['inr02c'] == 1.0]

    # Merge the two conditions: households selling meat AND having debts > avg_debts
    # We need to join on 'folio'
    result = households_selling_meat.merge(
        households_with_non_ag[['folio', 'crh04_2']],
        on='folio',
        how='inner'
    )

    # Filter rows where crh04_2 > avg_debts
    result = result[result['crh04_2'] > avg_debts]

    # Select and rename columns: "Household ID" and "Value pesos total debts + interests"
    result = result[['folio', 'crh04_2']].rename(columns={'folio': 'Household ID', 'crh04_2': 'Value pesos total debts + interests'})

    return result