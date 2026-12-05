import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables["ii_portad"]
    nna = tables["ii_nna"]
    crh = tables["ii_crh"]

    # Step 1: Filter for Oaxaca (ent == 20) to calculate average age
    # This is the set of all households whose State is Oaxaca
    oaxaca_households = portad[portad['ent'] == 20].copy()
    avg_age = oaxaca_households['edad'].mean()

    # Step 2: Merge tables to find households meeting all conditions
    # We need to join on folio to link the portad (age/state) with nna (business) and crh (loans)
    merged = oaxaca_households.merge(nna, on='folio', how='inner')
    merged = merged.merge(crh, on='folio', how='inner')

    # Step 3: Apply conditions
    # HHM owns/shares non-ag business is "Yes" -> nna01 == 1
    # Last 12 months money owed credit/loans is "Value" -> crh02_1 == 1
    filtered_households = merged[
        (merged['nna01'] == 1) &
        (merged['crh02_1'] == 1)
    ]

    # Step 4: Filter by Age > Average Age
    top_households = filtered_households[filtered_households['edad'] > avg_age]

    # Step 5: Sort by Age descending and take top 5
    top_5 = top_households.sort_values(by='edad', ascending=False).head(5)

    # Step 6: Return Folio and Age
    result = top_5[['folio', 'edad']]

    return result