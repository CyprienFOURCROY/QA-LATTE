import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]

    # Filter households where HHM uses land for farming (su01 == 1) and lost home to natural disaster (se01d == 1)
    mask_farming = df_se['se01d'] == 1.0
    mask_land_use = df_se['se01a'] == 1.0
    combined_mask = mask_farming & mask_land_use

    # Get folio of these households
    folios = df_se.loc[combined_mask, 'folio']

    # Merge with portad to get state information
    df_portad_filtered = df_portad[df_portad['folio'].isin(folios)]
    df_filtered = pd.merge(df_portad_filtered, df_nna, on='folio', how='inner')

    # Group by state and calculate average nna02 (number of non-ag businesses), ignoring NaN
    result = df_filtered.groupby('ent').agg(
        avg_nna02=('nna02', lambda x: x.mean(skipna=True)),
        count=('nna02', 'count')
    ).reset_index()

    # Filter states with more than 0 households
    result = result[result['count'] > 0]

    # Sort by average nna02 descending and take top 5
    result = result.sort_values('avg_nna02', ascending=False).head(5)

    # Sort by state for consistent output
    result = result.sort_values('ent')

    return result[['ent', 'avg_nna02', 'count']]