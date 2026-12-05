import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where HHM owns motor vehicle is "No" (ah03d == 3.0)
    # and Amount received directly Other Government Program > 0 (in02a10 > 0)
    motor_vehicle_no = df_ah[df_ah['ah03d'] == 3.0]
    gov_program_positive = df_in[df_in['in02a10'] > 0]

    # Merge these filtered dataframes on folio and ls
    merged = pd.merge(motor_vehicle_no, gov_program_positive, on=['folio', 'ls'])

    # Merge with portad to get state and age
    merged = pd.merge(merged, df_portad, on=['folio', 'ls'])

    # Group by state and count households
    state_counts = merged.groupby('ent').size().reset_index(name='count')

    # Find the minimum count across states
    min_count = state_counts['count'].min()

    # Filter states with count >= min_count
    valid_states = state_counts[state_counts['count'] >= min_count]['ent']

    # Filter merged dataframe to only include these states
    filtered = merged[merged['ent'].isin(valid_states)]

    # Group by state and calculate average age
    result = filtered.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('ent', 'size')
    ).reset_index()

    # Sort by average_age descending and take top 5
    result = result.sort_values('average_age', ascending=False).head(5)

    return result