import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Filter households with "Do not have savings" in crh01_1a
    no_savings = df_crh[df_crh['crh01_1a'] == 1.0]

    # Filter households that produce/sell canned goods = No (3.0)
    no_canned = df_inr[df_inr['inr02b'] == 3.0]

    # Filter households with financial assets/afores = Yes (1.0)
    has_financial = df_ah[df_ah['ah03h'] == 1.0]

    # Merge the filtered dataframes
    merged = no_savings.merge(no_canned, on='folio', how='inner')
    merged = merged.merge(has_financial, on='folio', how='inner')

    # Calculate average of su022 (Parcels/someone else's land)
    avg_su022 = df_su['su022'].mean()

    # Filter households where su022 > average
    filtered = merged.merge(df_su[['folio', 'su022']], on='folio', how='inner')
    filtered = filtered[filtered['su022'] > avg_su022]

    # Select required columns and sort by su022 descending
    result = filtered[['folio', 'crh01_1a', 'inr02b', 'ah03h', 'su022']].rename(columns={
        'folio': 'Household ID',
        'crh01_1a': 'Which type of institution HHM have savings: Do not have savings',
        'inr02b': 'Last 12 months HHM produce/sell canned goods',
        'ah03h': 'Value financial assets/afores?',
        'su022': '# Parcels/someone else\'s land'
    })

    # Sort by '# Parcels/someone else\'s land' descending
    result = result.sort_values('# Parcels/someone else\'s land', ascending=False)

    return result