import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM use a plot/land for showing/farming/vegetable is Yes (1)
    su_filtered = df_su[df_su['su01'] == 1.0]

    # Filter households where HHM owns electronic device is Yes (1)
    ah_filtered = df_ah[df_ah['ah03e'] == 1.0]

    # Merge the filtered dataframes on 'folio'
    merged = pd.merge(su_filtered, ah_filtered, on='folio', how='inner')

    # Convert Parcels/Owned Land (su021) to numeric, coerce errors to NaN
    merged['su021'] = pd.to_numeric(merged['su021'], errors='coerce')

    # Filter out rows with missing Parcels/Owned Land
    merged = merged.dropna(subset=['su021'])

    # Calculate total Value electronic device (ah04e_2), treating NaN as 0
    merged['ah04e_2'] = merged['ah04e_2'].fillna(0)

    # Group by Parcels/Owned Land (su021)
    grouped = merged.groupby('su021')

    # Calculate required metrics
    result = grouped.agg(
        avg_value_electronic_device=('ah04e_2', 'mean'),
        avg_total_plots=('su03', 'mean'),
        count=('folio', 'size')
    ).reset_index()

    # Sort by avg_value_electronic_device descending and take top 5
    result = result.sort_values('avg_value_electronic_device', ascending=False).head(5)

    # Rename columns for clarity
    result = result.rename(columns={
        'su021': 'Parcels_Owned_Land',
        'avg_value_electronic_device': 'avg_value_electronic_device',
        'avg_total_plots': 'avg_total_plots',
        'count': 'count'
    })

    return result