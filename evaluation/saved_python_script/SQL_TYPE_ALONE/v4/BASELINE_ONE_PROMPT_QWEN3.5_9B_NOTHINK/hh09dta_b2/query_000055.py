import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households where "How much money has the household paid in the last 12 months" is "Value"
    # This corresponds to crh03_1 == 1.0
    mask_paid_value = df_crh['crh03_1'] == 1.0

    # Filter households where "Last 12 months HHM produce/sell furniture" is "No"
    # This corresponds to inr02g == 3.0
    mask_no_furniture = df_inr['inr02g'] == 3.0

    # Merge the two conditions on 'folio'
    df_merged = df_crh.merge(df_inr, on='folio', how='inner')
    df_filtered = df_merged[mask_paid_value & mask_no_furniture]

    # Merge with portad to get the 'ent' (State) column
    df_final = df_filtered.merge(df_portad[['folio', 'ent']], on='folio', how='inner')

    # Group by 'ent' and count the number of households
    counts = df_final.groupby('ent').size().reset_index(name='count')

    # Calculate the average count across states
    avg_count = counts['count'].mean()

    # Filter states where the count is greater than the average
    result = counts[counts['count'] > avg_count]

    # Sort by count descending
    result = result.sort_values(by='count', ascending=False)

    return result