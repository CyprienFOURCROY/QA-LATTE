import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # 1. Identify households whose "HHM owns/shares non-ag business" is "Yes" (nna01 = 1)
    df_nna = tables["ii_nna"].copy()
    df_nna_yes = df_nna[df_nna['nna01'] == 1]

    # 2. Calculate the average "Value pesos total debts + interests" (crh04_2) for this group, ignoring missing values.
    avg_crh04_2 = tables["ii_crh"][df_nna_yes['folio']].dropna(subset=['crh04_2'])['crh04_2'].mean()

    # Handle case where average might be NaN if no matching data exists
    if pd.isna(avg_crh04_2):
        # If no data exists for the average calculation, no households can meet the criteria.
        return pd.DataFrame({"folio": [], "crh04_2": []})

    # 3. Identify households whose "Last 12 months HHM produce/sell meat" is "Yes" (inr03c = 1)
    df_inr = tables["ii_inr_enriched"].copy()
    df_inr_meat_yes = df_inr[df_inr['inr03c'] == 1]

    # 4. Identify households whose "Value pesos total debts + interests" (crh04_2) is greater than the calculated average.
    df_crh = tables["ii_crh"].copy()
    df_crh_high_debt = df_crh[df_crh['crh04_2'] > avg_crh04_2]

    # 5. Join the results:
    # Start with households selling meat (df_inr_meat_yes)
    result = pd.merge(
        df_inr_meat_yes,
        df_crh_high_debt,
        on='folio',
        how='inner'
    )

    # Select required columns: Household ID (folio) and Value pesos total debts + interests (crh04_2)
    result = result[['folio', 'crh04_2']]

    return result