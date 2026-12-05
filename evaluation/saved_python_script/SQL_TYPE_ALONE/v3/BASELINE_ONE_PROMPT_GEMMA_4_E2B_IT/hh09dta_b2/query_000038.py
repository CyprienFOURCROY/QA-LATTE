import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Step 1: Identify households where dairy production is "Yes" (inr02a = 1)
    df_dairy = df_in[df_in['inr02a'] == 1].copy()

    # Step 2: Identify households where Parcels/Owned Land is "Yes" (su021 = 1)
    df_land = df_su[df_su['su021'] == 1].copy()

    # Step 3: Find the intersection of these households (H)
    df_h = pd.merge(df_dairy[['folio']], df_land[['folio']], on='folio', how='inner')

    # Step 4: Calculate the average "Expense in tractor rental" (su235) for H
    # We ignore missing values (NaNs) by default in .mean()
    avg_tractor_rental = df_h['su235'].mean()

    # Step 5: Identify households in H whose "Expense in tractor rental" is greater than the average
    df_filtered = df_h[df_h['su235'] > avg_tractor_rental]

    # Step 6: Calculate the average "Age Interviewed" (edad) for this subset
    if not df_filtered.empty:
        avg_age = df_filtered['edad'].mean()
    else:
        # Handle case where no households meet the final criteria
        avg_age = np.nan

    return pd.DataFrame({"average_age": [avg_age]})