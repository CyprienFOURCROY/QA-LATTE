import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]

    # Step 1: Filter households where "HHM owns domestic appliance?" (ah03g) is "Yes" (1)
    # Ignore missing values (NaN)
    mask_appliance = df_ah['ah03g'] == 1.0
    df_filtered = df_ah[mask_appliance].copy()

    # Step 2: Calculate the average of "# Parcels/someone else's land" (su022) for these households
    # su022 is float32, values are likely integers or NaN
    avg_parcel = df_filtered['su022'].mean()

    # Step 3: Filter the full dataset (or the filtered one, but we need to check vlh condition on the same households)
    # We need households that satisfy:
    # 1. ah03g == 1
    # 2. su022 > avg_parcel
    # 3. vlh14 == 1 ("Entered force rob in business" is "Yes")

    # Create a boolean mask for condition 2 (su022 > avg_parcel)
    # Note: su022 might be NaN for some rows. The comparison will result in False for NaN.
    mask_parcel_greater = df_su['su022'] > avg_parcel

    # Create a boolean mask for condition 3 (vlh14 == 1)
    mask_rob_business = df_vlh['vlh14'] == 1.0

    # Merge conditions on 'folio'
    # First, get the folios that satisfy condition 2
    folios_parcel = df_su[mask_parcel_greater]['folio'].unique()
    
    # Get the folios that satisfy condition 3
    folios_rob = df_vlh[mask_rob_business]['folio'].unique()
    
    # Find intersection
    target_folios = np.intersect1d(folios_parcel, folios_rob)
    
    # Also ensure they are in the appliance filter (ah03g == 1)
    # Get folios from df_filtered
    folios_appliance = df_filtered['folio'].unique()
    
    final_folios = np.intersect1d(target_folios, folios_appliance)
    
    # Count the number of households
    count = len(final_folios)

    return pd.DataFrame({"count": [count]})