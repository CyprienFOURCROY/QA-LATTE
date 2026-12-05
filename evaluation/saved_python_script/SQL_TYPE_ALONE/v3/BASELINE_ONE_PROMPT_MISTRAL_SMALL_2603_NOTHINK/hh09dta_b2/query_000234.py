import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns living house (ah03a == 1)
    owns_living_house = df_ah[df_ah['ah03a'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(owns_living_house, df_portad, on=['folio', 'ls'], how='inner')

    # Calculate total value of living house (ah04a_2), treating missing as 0
    merged['value_living_house'] = merged['ah04a_2'].fillna(0)

    # Group by state (ent) and calculate average value
    result = merged.groupby('ent')['value_living_house'].mean().reset_index()

    # Sort by average value descending and take top 5
    result = result.sort_values('value_living_house', ascending=False).head(5)

    # Rename columns for clarity
    result.columns = ['State', 'Average_Value']

    return result