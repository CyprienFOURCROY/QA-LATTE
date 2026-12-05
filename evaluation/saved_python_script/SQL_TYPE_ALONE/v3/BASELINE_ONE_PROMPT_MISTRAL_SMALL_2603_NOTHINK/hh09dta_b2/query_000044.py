import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge portad with ah on folio and ls
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')

    # Filter for valid state values
    valid_states = [2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 25, 26, 28, 29, 30, 31, 32]
    merged = merged[merged['ent'].isin(valid_states)]

    # Filter for valid ah04a_1 values (1 for yes, 8 for DK)
    merged = merged[merged['ah04a_1'].isin([1, 8])]

    # Filter out missing values in ah04a_2 (value living house)
    merged = merged[merged['ah04a_2'].notna()]

    # Group by state and find max value of ah04a_2
    result = merged.groupby('ent')['ah04a_2'].max().reset_index()

    # Sort by max value descending and take top 5
    result = result.sort_values('ah04a_2', ascending=False).head(5)

    # Rename columns for clarity
    result = result.rename(columns={'ent': 'State', 'ah04a_2': 'Max_Value_Living_House'})

    return result