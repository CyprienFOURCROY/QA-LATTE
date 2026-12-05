import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Entered force rob in HH: Yes, into the dwelling you currently live in" is 1
    mask_robbed_current = df_vlh['vlh12a'] == 1.0
    df_robbed_current = df_vlh[mask_robbed_current]

    # Calculate average of "Total times entered rob house/business/parcel" for households with value > 0
    mask_total_robbed = df_vlh['vlh18'] > 0
    avg_total_robbed = df_vlh.loc[mask_total_robbed, 'vlh18'].mean()

    # Filter households where "Total times entered rob house/business/parcel" > average
    mask_above_avg = df_vlh['vlh18'] > avg_total_robbed
    df_above_avg = df_vlh[mask_above_avg]

    # Merge with portad to get state and age
    df_merged = pd.merge(df_above_avg, df_portad, on='folio')

    # Filter to keep only those who were robbed in current dwelling
    df_final = pd.merge(df_robbed_current, df_merged, on='folio')

    # Sort by "Total times entered rob house/business/parcel" descending and take top 5
    df_sorted = df_final.sort_values('vlh18_x', ascending=False).head(5)

    # Select required columns and rename for clarity
    result = df_sorted[['folio', 'vlh12a', 'vlh18_x', 'ent', 'edad']].rename(columns={
        'folio': 'Household ID',
        'vlh12a': 'Entered force rob in HH: Yes, into the dwelling you currently live in',
        'vlh18_x': 'Total times entered rob house/business/parcel',
        'ent': 'State',
        'edad': 'Age Interviewed'
    })

    return result