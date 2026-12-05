import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter households where "Total debts + interests" is "Value" and "HHM owns/shares non-ag business" is "Yes"
    crh_filtered = df_crh[df_crh['crh04_1'] == 1]
    nna_yes = df_nna[df_nna['nna01'] == 1]

    # Merge with nna_yes to get households that meet both conditions
    households_yes = pd.merge(crh_filtered, nna_yes, on='folio')

    # Calculate average "Value pesos total debts + interests" for households where "Total debts + interests" is "Value" and "HHM owns/shares non-ag business" is "No"
    crh_no = df_crh[df_crh['crh04_1'] == 1]
    nna_no = df_nna[df_nna['nna01'] == 2]
    households_no = pd.merge(crh_no, nna_no, on='folio')
    avg_debt_no = households_no['crh04_2'].mean()

    # Filter households where "Value pesos total debts + interests" > average_debt_no
    result = households_yes[households_yes['crh04_2'] > avg_debt_no]

    # Select required columns
    result = result[['folio', 'crh04_2', 'nna01']]

    return result