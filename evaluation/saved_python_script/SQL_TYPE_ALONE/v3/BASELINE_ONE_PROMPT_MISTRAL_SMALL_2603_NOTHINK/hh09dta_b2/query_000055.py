import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_in = tables["ii_in"]

    # Filter households where "Last 12 months received Liconsa Milk?" is "Yes"
    liconsa_yes = df_in[df_in['in03a'] == 1]

    # Merge with ii_ah to get electronic device values
    merged = pd.merge(liconsa_yes, df_ah, on=['folio', 'ls'], how='left')

    # Calculate total value of electronic devices (missing values count as 0)
    merged['electronic_device_value'] = merged['ah04e_2'].fillna(0)

    # Group by household and sum electronic device values
    household_totals = merged.groupby('folio')['electronic_device_value'].sum().reset_index()

    # Sort by total value descending and take top 10
    top_10 = household_totals.sort_values('electronic_device_value', ascending=False).head(10)

    # Merge back to get all information for these households
    result = pd.merge(top_10, df_in, on='folio', how='left')
    result = pd.merge(result, df_ah, on=['folio', 'ls'], how='left')

    return result