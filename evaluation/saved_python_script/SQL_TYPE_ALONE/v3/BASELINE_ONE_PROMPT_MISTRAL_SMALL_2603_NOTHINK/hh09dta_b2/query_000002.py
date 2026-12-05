import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Compute average age of arrival for households where family/friend was robbed in last 5 years
    avg_age_arrival = df_vlh[df_vlh['vlh08a'] == 1]['vlh03'].mean()

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh['vlh04'].isin([3, 4])]

    # Filter those with age of arrival less than the computed average
    result = unsafe_households[unsafe_households['vlh03'] < avg_age_arrival][['folio', 'vlh04', 'vlh03']]

    # Rename columns for output
    result = result.rename(columns={
        'folio': 'Household ID',
        'vlh04': 'Feel safe at home?',
        'vlh03': 'Age in which he arrived in house?'
    })

    return result