import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables["ii_portad"]
    crh = tables["ii_crh"]
    se = tables["ii_se"]

    # Step 1: Filter for Oaxaca (ent == 20.0)
    oaxaca = portad[portad['ent'] == 20.0].copy()

    # Step 2: Join with crh to get debt information
    oaxaca_crh = oaxaca.merge(crh, on='folio', how='inner')

    # Step 3: Calculate average debt for Oaxaca
    # We ignore missing values for the average calculation
    avg_debt = oaxaca_crh['crh04_2'].mean()

    # Step 4: Join with se to get crop information
    oaxaca_crh_se = oaxaca_crh.merge(se, on='folio', how='inner')

    # Step 5: Filter for valid "Last 5 years HH: lost total crop" (Yes or No)
    # se01e: 1.0 is Yes, 3.0 is No. We filter out NaNs.
    valid_crop = oaxaca_crh_se[oaxaca_crh_se['se01e'].notna()]

    # Step 6: Filter for debt > average
    # Ensure debt is not NaN for comparison
    result = valid_crop[valid_crop['crh04_2'].notna()]
    result = result[result['crh04_2'] > avg_debt]

    # Step 7: Select required columns
    # Household ID -> folio
    # Value pesos total debts + interests -> crh04_2
    # Last 5 years HH: lost total crop -> se01e
    final_df = result[['folio', 'crh04_2', 'se01e']].copy()

    return final_df