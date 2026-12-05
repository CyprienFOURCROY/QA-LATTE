import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Filter for households where "Do you know family/friend who has been assaulted house/business in the last 12 months?" is "Yes"
    assaulted_yes = df_vlh[df_vlh['vlh10b'] == 1.0]

    # Filter for households where "Saved" is 9 (meaning savings)
    saved_9 = df_se[df_se['se05_1i'] == 10.0]

    # Merge assaulted_yes and saved_9 on 'folio'
    assaulted_saved = pd.merge(assaulted_yes, saved_9, on='folio', how='inner')

    # Filter for households where "Total debts + interests" is "Value" (crh04_1 == 1.0)
    debts_value = df_crh[df_crh['crh04_1'] == 1.0]

    # Merge assaulted_saved with debts_value on 'folio'
    assaulted_saved_debts = pd.merge(assaulted_saved, debts_value, on='folio', how='inner')

    # Calculate the average "Value pesos total debts + interests" (crh04_2) over all households with "Total debts + interests" is "Value"
    avg_debt_all = df_crh[df_crh['crh04_1'] == 1.0]['crh04_2'].mean()

    # Filter households where "Value pesos total debts + interests" > avg_debt_all
    filtered = assaulted_saved_debts[assaulted_saved_debts['crh04_2'] > avg_debt_all]

    # Group by "Do you know family/friend who has been assaulted house/business in the last 12 months?" and "Saved"
    # Since we already filtered for assaulted_yes and saved_9, these are constant in the filtered set
    # So we just need to compute the average and count
    result = filtered.groupby(['vlh10b', 'se05_1i'])['crh04_2'].agg(['mean', 'size']).reset_index()
    result.columns = ['vlh10b', 'se05_1i', 'average_value_pesos_total_debts_interests', 'count']

    return result