import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_inr = tables["ii_inr"]

    # Filter households where "Feel safe at home?" is "Very safe" or "Safe" (1 or 2)
    safe_households = df_vlh[df_vlh['vlh04'].isin([1.0, 2.0])]['folio'].unique()

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]['folio'].unique()

    # Intersection of both conditions
    target_households = set(safe_households) & set(dairy_producers)

    # Merge with portad to get state and age information
    merged = pd.merge(
        df_portad[df_portad['folio'].isin(target_households)],
        df_vlh[df_vlh['folio'].isin(target_households)][['folio', 'vlh04']],
        on='folio'
    )

    # Group by state and calculate counts and average age
    result = merged.groupby('ent').agg(
        count=('folio', 'count'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Sort by count descending and take top 5
    result = result.sort_values('count', ascending=False).head(5)

    # Rename columns for clarity
    result = result.rename(columns={'ent': 'state'})

    return result[['state', 'count', 'avg_age']]