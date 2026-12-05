import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM does not own living house (ah03a == 3.0)
    no_living_house = df_ah[df_ah['ah03a'] == 3.0]

    # Merge with portad to get state and age information
    merged = pd.merge(no_living_house, df_portad, on=['folio', 'ls'], how='inner')

    # Group by state and calculate average age and count
    result = merged.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        count=('ent', 'size')
    ).reset_index()

    # Filter states with at least 20 households
    result = result[result['count'] >= 20]

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

    # Rename columns for output
    result = result.rename(columns={
        'ent': 'state',
        'avg_age': 'average_age',
        'count': 'household_count'
    })

    # Reorder columns
    result = result[['state', 'average_age', 'household_count']]

    return result