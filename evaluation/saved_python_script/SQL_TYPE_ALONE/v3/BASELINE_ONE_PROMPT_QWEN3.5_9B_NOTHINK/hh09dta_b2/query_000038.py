import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_inr, on='folio', how='inner')
    df = df.merge(df_su, on='folio', how='inner')

    # Filter: "Last 12 months HHM produce/sell dairy food" is "Yes" (inr02a == 1)
    # AND "Parcels/Owned Land" is "Yes" (su021 == 1)
    mask = (df['inr02a'] == 1) & (df['su021'] == 1)
    df_filtered = df[mask]

    if df_filtered.empty:
        return pd.DataFrame({"average_age": [np.nan]})

    # Calculate average "Expense in tractor rental" (su235) over filtered households, ignoring NaN
    avg_tractor_rental = df_filtered['su235'].mean()

    # Filter again: "Expense in tractor rental" > average
    mask_tractor = df_filtered['su235'] > avg_tractor_rental
    df_final = df_filtered[mask_tractor]

    if df_final.empty:
        return pd.DataFrame({"average_age": [np.nan]})

    # Compute average "Age Interviewed" (edad) over these households
    avg_age = df_final['edad'].mean()

    return pd.DataFrame({"average_age": [avg_age]})