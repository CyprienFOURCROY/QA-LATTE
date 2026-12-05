import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns motor vehicle (ah03d == 1)
    motor_vehicle_owners = df_ah[df_ah['ah03d'] == 1.0]

    # Merge with portad to get state and age information
    merged = pd.merge(
        motor_vehicle_owners,
        df_portad,
        on=['folio', 'ls'],
        how='inner'
    )

    # Group by state (ent) and calculate average age and count
    grouped = merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('ent', 'size')
    ).reset_index()

    # Filter states with at least 5 households
    filtered = grouped[grouped['count'] >= 5]

    # Sort by average age descending and take top 5
    top5 = filtered.sort_values('avg_age', ascending=False).head(5)

    # Select and rename columns for output
    result = top5[['ent', 'avg_age', 'count']].rename(
        columns={'ent': 'state', 'avg_age': 'average_age', 'count': 'num_households'}
    )

    return result