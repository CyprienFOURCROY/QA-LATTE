import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_crh, on='folio', how='inner')
    merged = merged.merge(df_inr, on='folio', how='inner')
    merged = merged.merge(df_ah, on='folio', how='inner')
    merged = merged.merge(df_su, on='folio', how='inner')

    # Filter 1: "Which type of institution HHM have savings: Do not have savings" is "Do not have savings"
    # This corresponds to crh01_1a == 1.0
    mask1 = merged['crh01_1a'] == 1.0

    # Filter 2: "Last 12 months HHM produce/sell canned goods" is "No"
    # This corresponds to inr02b == 3.0
    mask2 = merged['inr02b'] == 3.0

    # Filter 3: "Value financial assets/afores?" is "Yes"
    # This corresponds to ah03h == 1.0
    mask3 = merged['ah03h'] == 1.0

    # Filter 4: "# Parcels/someone else's land" > average
    # This corresponds to su022 > mean(su022) ignoring NaNs
    avg_su022 = merged['su022'].mean()
    mask4 = merged['su022'] > avg_su022

    # Apply all filters
    filtered_df = merged[mask1 & mask2 & mask3 & mask4]

    # Select required columns
    result_df = filtered_df[['folio', 'crh01_1a', 'inr02b', 'ah03h', 'su022']].copy()

    # Rename columns to match the requested output names
    result_df = result_df.rename(columns={
        'folio': 'Household ID',
        'crh01_1a': 'Which type of institution HHM have savings: Do not have savings',
        'inr02b': 'Last 12 months HHM produce/sell canned goods',
        'ah03h': 'Value financial assets/afores?',
        'su022': '# Parcels/someone else's land'
    })

    # Sort by '# Parcels/someone else's land' descending
    result_df = result_df.sort_values(by='# Parcels/someone else\'s land', ascending=False)

    return result_df