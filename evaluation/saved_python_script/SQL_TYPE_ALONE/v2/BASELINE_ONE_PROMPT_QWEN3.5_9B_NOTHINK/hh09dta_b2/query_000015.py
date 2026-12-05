import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_crh = tables["ii_crh"]
    df_vlh = tables["ii_vlh"]

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20].copy()

    # Calculate average age for Oaxaca
    avg_age_oaxaca = df_oaxaca['edad'].mean()

    # Filter for Age > average age
    df_filtered = df_oaxaca[df_oaxaca['edad'] > avg_age_oaxaca].copy()

    # Merge with nna to filter "HHM owns/shares non-ag business" == "Yes" (nna01 == 1)
    df_merged_nna = df_filtered.merge(df_nna, on='folio', how='inner')
    df_nna_yes = df_merged_nna[df_merged_nna['nna01'] == 1].copy()

    # Merge with crh to filter debt status
    # "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1) or "Did not incur debts..." (2)
    df_merged_crh = df_nna_yes.merge(df_crh, on='folio', how='inner')
    df_debt_valid = df_merged_crh[(df_merged_crh['crh02_1'] == 1) | (df_merged_crh['crh02_1'] == 2)].copy()

    # Merge with vlh to filter safety status
    # "Feel safe at home?" (vlh04) is "Very safe" (1) or "Safe" (2)
    df_merged_vlh = df_debt_valid.merge(df_vlh, on='folio', how='inner')
    df_safe = df_merged_vlh[(df_merged_vlh['vlh04'] == 1) | (df_merged_vlh['vlh04'] == 2)].copy()

    # Group by crh02_1 and count
    result = df_safe.groupby('crh02_1').size().reset_index(name='count')

    # Sort by count descending
    result = result.sort_values('count', ascending=False)

    return result