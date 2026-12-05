import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    unsafe_households = df_vlh[df_vlh['vlh04'].isin([3.0, 4.0])]

    # Merge with portad to get age and state information
    merged = pd.merge(unsafe_households, df_portad, on='folio', how='inner')

    # Group by state and calculate average age and count
    result = merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('ent', 'size')
    ).reset_index()

    # Filter states with at least 20 households
    result = result[result['count'] >= 20]

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

    # Select and rename columns for output
    result = result[['ent', 'avg_age', 'count']].rename(
        columns={'ent': 'state', 'avg_age': 'average_age', 'count': 'num_households'}
    )

    return result