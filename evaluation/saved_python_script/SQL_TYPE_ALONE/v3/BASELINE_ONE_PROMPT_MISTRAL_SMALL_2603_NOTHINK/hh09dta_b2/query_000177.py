import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]

    # Filter households where HHM owns motor vehicle (ah03d == 1)
    owns_vehicle = df_ah[df_ah['ah03d'] == 1.0]

    # Filter households where HHM had disease/accident/hospital in last 5 years (se01b == 1)
    had_illness = df_se[df_se['se01b'] == 1.0]

    # Merge these households
    merged = pd.merge(owns_vehicle, had_illness, on=['folio', 'ls'])

    # Get Value motor vehicle (ah04d_2) for these households
    vehicle_values = merged[['folio', 'ls', 'ah04d_2']].dropna()

    # Calculate average value
    avg_value = vehicle_values['ah04d_2'].mean()

    # Filter households with value less than average
    result = merged[merged['ah04d_2'] < avg_value]

    # Merge with portad to get all recorded information
    final_result = pd.merge(result, df_portad, on=['folio', 'ls'])

    return final_result