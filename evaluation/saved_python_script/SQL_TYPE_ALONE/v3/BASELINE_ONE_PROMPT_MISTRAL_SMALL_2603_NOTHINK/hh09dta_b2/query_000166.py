import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]

    # Filter ii_inr for households where "HHM decide money selling: dairy food" is "The respondent" (value 1)
    inr_filtered = df_inr[df_inr['inr05a_1'] == 1.0]

    # Merge with ii_portad to get state information
    merged = pd.merge(inr_filtered, df_portad, on='folio', how='inner')

    # Filter ii_vlh for households where "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes" (value 1)
    vlh_filtered = df_vlh[df_vlh['vlh08a'] == 1.0]

    # Merge with previous result to get households that meet both conditions
    final_merged = pd.merge(merged, vlh_filtered, on='folio', how='inner')

    # Group by state and calculate average age and count
    result = final_merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('folio', 'size')
    ).reset_index()

    # Filter states with at least 2 households
    result = result[result['count'] >= 2]

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

    # Select and rename columns
    result = result[['ent', 'avg_age', 'count']].rename(columns={
        'ent': 'state',
        'avg_age': 'average_age',
        'count': 'num_households'
    })

    return result