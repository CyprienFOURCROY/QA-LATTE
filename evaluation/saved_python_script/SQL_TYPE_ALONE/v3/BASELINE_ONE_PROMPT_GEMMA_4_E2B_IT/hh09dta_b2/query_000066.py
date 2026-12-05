import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Step 1: Filter households where "HHM owns motor vehicle?" (ah03d) is "Yes" (1)
    df_motor_vehicle = df_ah[df_ah['ah03d'] == 1]

    # Step 2: Merge the filtered data with ii_portad to get age and state information
    # We merge on 'folio' and 'ls'
    merged_df = pd.merge(
        df_motor_vehicle[['folio', 'ls']],
        df_portad,
        on=['folio', 'ls']
    )

    # Step 3: Group by State ('ent') and calculate average age and count
    state_stats = merged_df.groupby('ent').agg(
        avg_edad=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()

    # Step 4: Filter for states with at least 5 households
    filtered_stats = state_stats[state_stats['count'] >= 5]

    # Step 5: Sort by average age and select the top 5
    result = filtered_stats.sort_values(by='avg_edad', ascending=False).head(5)

    # Select and rename columns for final output clarity
    return result[['ent', 'avg_edad', 'count']]