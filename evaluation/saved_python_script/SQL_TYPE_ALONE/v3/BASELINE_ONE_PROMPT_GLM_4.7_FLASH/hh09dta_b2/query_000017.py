import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    portad = tables["ii_portad"]
    vlh = tables["ii_vlh"]

    # Filter for Oaxaca (ent == 20.0)
    oaxaca_households = portad[portad['ent'] == 20.0][['folio']]

    # Merge with vlh to get the specific metric
    merged = oaxaca_households.merge(vlh, on='folio', how='inner')

    # Drop missing values for the metric
    valid_data = merged.dropna(subset=['vlh18a'])

    # Calculate average
    avg_vlh18a = valid_data['vlh18a'].mean()

    # Filter households above average
    result = valid_data[valid_data['vlh18a'] > avg_vlh18a]

    # Select and rename columns
    result = result[['folio', 'vlh18a']].copy()
    result.columns = ['Household ID', 'Total times entered rob house/business/parcel since 2005']

    return result