import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    df_ah = tables['ii_ah']
    df_in = tables['ii_in']
    df_portad = tables['ii_portad']

    # Merge ii_ah and ii_in on folio to link household attributes
    df_ah_in = pd.merge(df_ah, df_in, on='folio', how='inner')

    # Filter: HHM owns motor vehicle? is "No" (3) and Amount received directly Other Gov Program > 0
    # Note: ah03d is float32, so we compare to 3.0
    mask = (df_ah_in['ah03d'] == 3.0) & (df_ah_in['in02a10'] > 0)
    df_filtered = df_ah_in[mask]

    # Get the set of valid folios (households) that meet the criteria
    valid_folios = set(df_filtered['folio'])

    # Filter ii_portad to only include individuals from these households
    # We need to match on folio and ls to get individual data
    df_portad_filtered = df_portad[df_portad['folio'].isin(valid_folios)]

    # Group by State (ent) to calculate metrics
    # ent is float32, so 20.0
    result = df_portad_filtered.groupby('ent').agg(
        count=('folio', 'nunique'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Find the minimum count across states
    min_count = result['count'].min()

    # Filter states with count >= min_count
    result = result[result['count'] >= min_count]

    # Sort by average age descending to get the highest averages first
    result = result.sort_values('avg_age', ascending=False)

    # Select top 5
    result = result.head(5)

    return result