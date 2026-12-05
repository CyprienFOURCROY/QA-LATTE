import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Extract tables
    portad = tables['ii_portad']
    crh = tables['ii_crh']
    income = tables['ii_in']

    # Merge portad and crh on folio
    merged = pd.merge(portad, crh, on='folio')

    # Apply filters from crh and portad
    # State is Oaxaca (ent == 20)
    # Savings: Bank (crh01_1b == 2)
    # Money owed: Value (crh02_1 == 1)
    filtered = merged[
        (merged['ent'] == 20) &
        (merged['crh01_1b'] == 2) &
        (merged['crh02_1'] == 1)
    ]

    # Merge with income table
    final_df = pd.merge(filtered, income, on='folio')

    # Apply filter: Amount received directly Other Government Program > 0
    final_df = final_df[final_df['in02a10'] > 0]

    # Calculate average age
    avg_age = final_df['edad'].mean()

    # Return as DataFrame
    return pd.DataFrame({"average_age": [avg_age]})