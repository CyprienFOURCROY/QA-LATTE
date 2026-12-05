import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_inr = tables["ii_inr"]

    # Filter households where "Parcels/Owned Land" is "Yes" (su021 == 1)
    # and "Last 12 months HHM produce/sell egg" is "Yes" (inr02d == 1)
    filtered_su = df_su[df_su['su021'] == 1.0]
    filtered_inr = df_inr[df_inr['inr02d'] == 1.0]

    # Merge the filtered dataframes on 'folio'
    merged = pd.merge(filtered_su, filtered_inr, on='folio')

    # Merge with portad to get 'edad' and 'ent'
    merged = pd.merge(merged, df_portad, on='folio')

    # Group by 'ent' (state) and calculate count and average age
    result = merged.groupby('ent').agg(
        num_households=('folio', 'count'),
        avg_age=('edad', 'mean')
    ).reset_index()

    # Filter to include only states with at least 2 households
    result = result[result['num_households'] >= 2]

    # Sort by state for consistent output
    result = result.sort_values('ent')

    return result