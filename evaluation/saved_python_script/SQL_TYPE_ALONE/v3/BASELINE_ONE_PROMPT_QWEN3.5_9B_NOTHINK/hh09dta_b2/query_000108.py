import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]

    # Merge tables on 'folio'
    df_merged = df_portad.merge(df_ah, on='folio', how='inner')
    df_merged = df_merged.merge(df_crh, on='folio', how='inner')

    # Condition 1: "HHM owns motor vehicle?" is "Yes"
    # Column: ah03d (1: Yes, 3: No)
    mask_owns_vehicle = df_merged['ah03d'] == 1.0

    # Condition 2: "Last 12 months money owed credit/loans" is "Value"
    # Column: crh02_1 (1: Value, 2: Did not incur debts, 8: DK)
    mask_debt_value = df_merged['crh02_1'] == 1.0

    # Filter for households meeting both conditions
    df_filtered = df_merged[mask_owns_vehicle & mask_debt_value]

    # Calculate average age for households where "HHM owns motor vehicle?" is "No"
    # Column: ah03d == 3.0
    df_no_vehicle = df_merged[df_merged['ah03d'] == 3.0]
    avg_age_no_vehicle = df_no_vehicle['edad'].mean()

    # Filter the main filtered set for age > average_age_no_vehicle
    final_mask = df_filtered['edad'] > avg_age_no_vehicle
    df_final = df_filtered[final_mask]

    # Count the total number of households
    count = len(df_final)

    return pd.DataFrame({"total_households": [count]})