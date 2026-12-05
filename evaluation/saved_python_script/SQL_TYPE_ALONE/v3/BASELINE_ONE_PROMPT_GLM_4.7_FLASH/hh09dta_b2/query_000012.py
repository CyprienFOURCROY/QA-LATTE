import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    portad = tables["ii_portad"]
    nna = tables["ii_nna"]

    # Filter for Oaxaca (ent = 20)
    oaxaca_portad = portad[portad['ent'] == 20]

    # Merge with nna table to get business ownership
    merged = oaxaca_portad.merge(nna, on='folio', how='inner')

    # Calculate average age for households with nna01 == 2 (No business)
    avg_age_no_business = merged[merged['nna01'] == 2.0]['edad'].mean()

    # Filter for nna01 == 1 (Yes business) and age > average
    result = merged[(merged['nna01'] == 1.0) & (merged['edad'] > avg_age_no_business)]

    # Select required columns
    return result[['folio', 'edad', 'nna01']]