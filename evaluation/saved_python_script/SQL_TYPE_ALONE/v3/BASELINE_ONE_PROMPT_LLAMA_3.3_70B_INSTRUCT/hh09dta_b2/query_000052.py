import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Filter households whose "Total debts + interests" is "Value" and whose "HHM owns/shares non-ag business" is "Yes"
    df_crh_filtered = df_crh[df_crh['crh04_1'] == 1]
    df_nna_filtered = df_nna[df_nna['nna01'] == 1]

    # Merge the two dataframes on "Household ID"
    df_merged = pd.merge(df_crh_filtered, df_nna_filtered, on='folio')

    # Filter households whose "HHM owns/shares non-ag business" is "No"
    df_nna_no = df_nna[df_nna['nna01'] == 2]

    # Merge the two dataframes on "Household ID"
    df_crh_no = pd.merge(df_crh, df_nna_no, on='folio')

    # Filter households whose "Total debts + interests" is "Value"
    df_crh_no_filtered = df_crh_no[df_crh_no['crh04_1'] == 1]

    # Compute the average "Value pesos total debts + interests" (ignoring missing values)
    avg_debts = df_crh_no_filtered['crh04_2'].dropna().mean()

    # Filter households whose "Value pesos total debts + interests" is greater than the average
    df_result = df_merged[df_merged['crh04_2'] > avg_debts]

    # Select the required columns
    df_result = df_result[['folio', 'crh04_2', 'nna01']]

    return df_result