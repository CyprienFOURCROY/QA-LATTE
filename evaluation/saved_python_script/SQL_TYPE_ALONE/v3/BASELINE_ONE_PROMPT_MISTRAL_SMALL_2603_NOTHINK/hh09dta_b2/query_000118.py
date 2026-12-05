import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_vlh to get 'vlh04' (Feel safe at home)
    merged_vlh = pd.merge(oaxaca_households, df_vlh, on='folio', how='inner')
    unsafe_households = merged_vlh[merged_vlh['vlh04'].isin([3.0, 4.0])]

    # Merge with ii_ah to get 'ah03a' (HHM owns living house) and 'ah04a_2' (Value living house)
    merged_ah = pd.merge(unsafe_households, df_ah, on=['folio', 'ls'], how='inner')
    target_households = merged_ah[merged_ah['ah03a'] == 1.0]

    # Calculate average value of living house (ignoring NaN)
    avg_value = target_households['ah04a_2'].mean()

    # Filter households where value > average
    result = target_households[target_households['ah04a_2'] > avg_value][['folio', 'ls', 'ah04a_2']]
    result = result.rename(columns={'folio': 'Household ID', 'ls': 'Individual ID', 'ah04a_2': 'Value living house'})

    return result