import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_portad[df_portad['ent'] == 20]

    # Merge with vlh to get "Feel safe at home?" (vlh04)
    df_vlh_oaxaca = df_oaxaca.merge(df_vlh, on='folio', how='inner')

    # Filter for "Unsafe" (3) or "Very unsafe" (4)
    df_unsafe = df_vlh_oaxaca[(df_vlh_oaxaca['vlh04'] == 3) | (df_vlh_oaxaca['vlh04'] == 4)]

    # Merge with ah to get "HHM owns living house?" (ah03a)
    df_owns = df_unsafe.merge(df_ah, on=['folio', 'ls'], how='inner')

    # Filter for "Yes" (1)
    df_owns_yes = df_owns[df_owns['ah03a'] == 1]

    # Calculate average "Value living house" (ah04a_2) ignoring NaNs
    avg_value = df_owns_yes['ah04a_2'].mean()

    # Filter households where value > average
    result = df_owns_yes[df_owns_yes['ah04a_2'] > avg_value][['folio', 'ls', 'ah04a_2']]

    # Rename columns as requested
    result = result.rename(columns={'folio': 'Household ID', 'ls': 'Individual ID', 'ah04a_2': 'Value living house'})

    return result