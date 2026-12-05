import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on folio and ls
    merged = pd.merge(df_portad, df_vlh, on=['folio', 'ls'], how='inner')

    # Filter for households where "Feel safe at home?" is "Very safe" or "Safe"
    safe_mask = merged['vlh04'].isin([1, 2])
    safe_df = merged[safe_mask]

    # Group by state and calculate average age and count
    result = safe_df.groupby('ent').agg(
        avg_age=('edad', 'mean'),
        num_households=('ent', 'size')
    ).reset_index()

    # Sort by average age descending and take top 5
    result = result.sort_values('avg_age', ascending=False).head(5)

    # Rename columns for output
    result = result.rename(columns={
        'ent': 'state',
        'avg_age': 'average_age',
        'num_households': 'num_households'
    })

    return result[['state', 'average_age', 'num_households']]