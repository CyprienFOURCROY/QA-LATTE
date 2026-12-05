import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (1)
    # and "Parcels/Owned Land" is "Yes" (1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]
    owned_land = df_su[df_su['su021'] == 1.0]

    # Merge these households
    merged = pd.merge(dairy_producers, owned_land, on='folio')

    # Calculate average "Expense in tractor rental" (su235) over these households
    avg_tractor_rental = merged['su235'].mean(skipna=True)

    # Filter households where "Expense in tractor rental" > average
    filtered = merged[merged['su235'] > avg_tractor_rental]

    # Merge with portad to get age
    result = pd.merge(filtered, df_portad, on='folio')

    # Calculate average age
    avg_age = result['edad'].mean(skipna=True)

    return pd.DataFrame({"average_age": [avg_age]})