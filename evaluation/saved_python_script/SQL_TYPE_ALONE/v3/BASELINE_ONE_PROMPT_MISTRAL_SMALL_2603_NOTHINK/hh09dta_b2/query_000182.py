import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]

    # Filter households in Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with vlh table to get robbery data
    merged = pd.merge(oaxaca_households, df_vlh, on='folio', how='inner')

    # Calculate average of vlh18a for households with vlh18a > 0
    avg_robbery = merged[merged['vlh18a'] > 0]['vlh18a'].mean()

    # Filter households with vlh18a > avg_robbery
    filtered = merged[merged['vlh18a'] > avg_robbery]

    # Sort by original order (assuming index preserves original order)
    filtered = filtered.sort_index()

    # Select first 10 and return required columns
    result = filtered[['folio', 'vlh18a', 'ent']].head(10)
    result = result.rename(columns={'folio': 'Household ID', 'vlh18a': 'Total times entered rob house/business/parcel since 2005', 'ent': 'State'})

    return result