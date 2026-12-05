import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households where HHM uses land for farming (su01 == 1)
    su_filtered = df_su[df_su['su01'] == 1.0]

    # Filter households with at least 1 non-ag business (nna01 == 1 and nna02 >= 1)
    nna_filtered = df_nna[(df_nna['nna01'] == 1.0) & (df_nna['nna02'] >= 1.0)]

    # Filter households where HHM owns a motor car (ah03d1 == 1)
    ah_filtered = df_ah[df_ah['ah03d1'] == 1.0]

    # Filter households where total debts + interests is "Value" (crh04_1 == 1)
    crh_filtered = df_crh[df_crh['crh04_1'] == 1.0]

    # Merge filtered tables on 'folio'
    merged = su_filtered.merge(nna_filtered, on='folio', how='inner') \
                       .merge(ah_filtered, on='folio', how='inner') \
                       .merge(crh_filtered, on='folio', how='inner')

    # Calculate average of 'crh04_2' (Value pesos total debts + interests)
    avg_debt = merged['crh04_2'].mean()

    # Filter households where 'crh04_2' > average
    result = merged[merged['crh04_2'] > avg_debt]

    # Get first 10 in original order (using the index to preserve order)
    result = result.iloc[:10]

    # Return required columns
    return pd.DataFrame({
        'Household ID': result['folio'],
        'Value pesos total debts + interests': result['crh04_2']
    })