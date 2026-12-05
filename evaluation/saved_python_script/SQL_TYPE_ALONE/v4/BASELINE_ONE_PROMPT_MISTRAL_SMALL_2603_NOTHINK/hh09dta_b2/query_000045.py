import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]

    # Filter households that produce/sell canned goods (inr02b == 1)
    canned_goods = df_inr[df_inr['inr02b'] == 1.0]

    # Merge with crh table to get crh03_2 (Value money paid in pesos last 12 months)
    merged = pd.merge(canned_goods, df_crh, on='folio', how='inner')

    # Filter rows where crh03_2 > 0
    filtered = merged[merged['crh03_2'] > 0]

    # Merge with portad to get state information
    result = pd.merge(filtered, df_portad, on='folio', how='inner')

    # Group by state and calculate average and count
    grouped = result.groupby('ent').agg(
        avg_value=('crh03_2', 'mean'),
        count=('crh03_2', 'size')
    ).reset_index()

    # Filter groups with average > 0
    filtered_groups = grouped[grouped['avg_value'] > 0]

    # Sort by average value descending
    sorted_groups = filtered_groups.sort_values('avg_value', ascending=False)

    # Return the required columns
    return sorted_groups[['ent', 'avg_value', 'count']]