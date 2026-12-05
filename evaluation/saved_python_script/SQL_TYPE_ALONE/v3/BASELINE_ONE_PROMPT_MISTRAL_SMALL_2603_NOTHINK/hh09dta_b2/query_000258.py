import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on 'folio' and 'ls'
    merged = pd.merge(df_portad, df_inr, on=['folio', 'ls'])
    merged = pd.merge(merged, df_vlh, on=['folio', 'ls'])

    # Filter for households where "Feel safe at home?" is "Very safe" (1)
    safe_households = merged[merged['vlh04'] == 1.0]

    # Filter for households where "HHM decide money selling: meat" is "The respondent" (1)
    respondent_meat = safe_households[safe_households['inr05c_1'] == 1.0]

    # Group by 'ent' (State) and calculate average age and count
    result = respondent_meat.groupby('ent').agg(
        average_age=('edad', 'mean'),
        count=('edad', 'size')
    ).reset_index()

    # Sort by average_age descending and take top 5
    result = result.sort_values('average_age', ascending=False).head(5)

    # Rename 'ent' to 'State'
    result = result.rename(columns={'ent': 'State'})

    return result