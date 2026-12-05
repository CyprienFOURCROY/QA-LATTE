import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (value 1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(dairy_producers, df_portad, on='folio')

    # Calculate total "Amount received directly Other Government Program" (in02a10)
    # Missing values count as 0
    merged['total_other_gov'] = merged['in02a10'].fillna(0)

    # Group by state and calculate average
    result = merged.groupby('ent')['total_other_gov'].mean().reset_index()

    # Sort by average in descending order and take top 2
    result = result.sort_values('total_other_gov', ascending=False).head(2)

    # Rename columns for clarity
    result = result.rename(columns={'ent': 'state', 'total_other_gov': 'average_amount'})

    return result