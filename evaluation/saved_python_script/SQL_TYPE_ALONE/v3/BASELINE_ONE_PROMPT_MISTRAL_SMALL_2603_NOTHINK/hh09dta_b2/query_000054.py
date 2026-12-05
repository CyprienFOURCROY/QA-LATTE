import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where age > 60
    elderly = df_portad[df_portad['edad'] > 60]

    # Merge with ii_in to get program amounts
    merged = elderly.merge(df_in, on='folio', how='inner')

    # Calculate total amount received directly from Other Government Program
    # Missing values count as 0
    merged['total_other_gov'] = merged['in02a10'].fillna(0)

    # Group by state and calculate average
    result = merged.groupby('ent')['total_other_gov'].mean().reset_index()

    # Rename columns for clarity
    result.columns = ['State', 'Average_Total_Other_Gov_Program']

    return result