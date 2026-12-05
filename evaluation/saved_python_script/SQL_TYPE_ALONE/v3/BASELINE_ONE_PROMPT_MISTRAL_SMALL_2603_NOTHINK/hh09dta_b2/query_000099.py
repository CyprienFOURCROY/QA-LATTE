import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households where pension was received in pesos (in01e_1 == 1)
    pension_received = df_in[df_in['in01e_1'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(pension_received, df_portad, on=['folio', 'ls'], how='left')

    # Calculate total pension amount (use 0 for missing values)
    merged['pension_amount'] = merged['in01e_2'].fillna(0)

    # Group by state and calculate average pension amount
    result = merged.groupby('ent')['pension_amount'].mean().reset_index()

    # Sort by average pension amount descending
    result = result.sort_values('pension_amount', ascending=False)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Pension_Amount']

    return result