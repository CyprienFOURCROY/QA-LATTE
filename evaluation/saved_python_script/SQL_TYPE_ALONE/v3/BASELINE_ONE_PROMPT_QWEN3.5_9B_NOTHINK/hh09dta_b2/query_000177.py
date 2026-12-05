import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_inr = tables["ii_inr"]
    df_nna = tables["ii_nna"]
    df_se = tables["ii_se"]

    # Filter households where "HHM owns motor vehicle?" is Yes (1)
    # Column: ah03d
    mask_vehicle = df_ah['ah03d'] == 1.0

    # Filter households where "Last 5 years HH: disease/accident/hospital HHM?" is Yes (1)
    # Column: se01b
    mask_health = df_se['se01b'] == 1.0

    # Combine masks
    mask_combined = mask_vehicle & mask_health

    # Get the subset of households meeting both criteria
    df_filtered = df_ah[mask_combined].copy()

    # Calculate the average "Value motor vehicle" (ah04d_2) for these households, ignoring NaN
    avg_value_vehicle = df_filtered['ah04d_2'].dropna().mean()

    # Filter the subset to keep only those where "Value motor vehicle" (ah04d_2) is less than the average
    # We must handle NaN values in the comparison (they are not less than the average)
    df_result = df_filtered[df_filtered['ah04d_2'] < avg_value_vehicle]

    # Merge with other tables to get all recorded information for these households
    # Join on 'folio'
    df_merged = df_result.merge(df_portad, on='folio', how='left')
    df_merged = df_merged.merge(df_inr, on='folio', how='left')
    df_merged = df_merged.merge(df_nna, on='folio', how='left')
    df_merged = df_merged.merge(df_se, on='folio', how='left')

    return df_merged