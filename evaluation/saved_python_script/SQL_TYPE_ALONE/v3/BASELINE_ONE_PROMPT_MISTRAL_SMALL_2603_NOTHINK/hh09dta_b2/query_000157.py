import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Filter households where HHM owns/shares non-ag business (nna01 == 1.0)
    hh_with_business = df_nna[df_nna['nna01'] == 1.0]['folio'].unique()

    # Filter vlh data for these households and where vlh18a is not NaN
    vlh_filtered = df_vlh[df_vlh['folio'].isin(hh_with_business) & df_vlh['vlh18a'].notna()]

    # Calculate average of vlh18a (Total times entered rob house/business/parcel since 2005)
    avg_vlh18a = vlh_filtered['vlh18a'].mean()

    # Filter households where vlh18a > average
    hh_above_avg = vlh_filtered[vlh_filtered['vlh18a'] > avg_vlh18a]

    # Merge with portad to get state information
    result = pd.merge(
        hh_above_avg[['folio', 'vlh18a']],
        df_portad[['folio', 'ent']],
        on='folio',
        how='left'
    )

    # Rename columns for output
    result = result.rename(columns={
        'folio': 'Household ID',
        'ent': 'State',
        'vlh18a': 'Total times entered rob house/business/parcel since 2005'
    })

    return result