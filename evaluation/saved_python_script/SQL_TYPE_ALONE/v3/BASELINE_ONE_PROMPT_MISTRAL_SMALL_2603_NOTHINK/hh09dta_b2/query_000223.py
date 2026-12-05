import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households that produce/sell dairy food (inr02a == 1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Filter households that use a plot/land for farming (su01 == 1)
    farming_households = df_su[df_su['su01'] == 1.0]

    # Merge the two filtered datasets on 'folio'
    merged = pd.merge(dairy_producers, farming_households, on='folio', how='inner')

    # Merge with portad to get age and state information
    result = pd.merge(merged, df_portad, on='folio', how='inner')

    # Group by state and calculate average age and count
    grouped = result.groupby('ent').agg(
        average_age=('edad', 'mean'),
        num_households=('folio', 'nunique')
    ).reset_index()

    # Filter groups with more than 0 households (always true after merge, but included for clarity)
    filtered = grouped[grouped['num_households'] > 0]

    # Sort by average_age descending
    sorted_result = filtered.sort_values('average_age', ascending=False)

    # Return the final DataFrame with the required columns
    return sorted_result[['ent', 'average_age', 'num_households']]