import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Filter households where "Feel safe at home?" is "Very safe" (1) and "HHM owns/shares non-ag business" is "Yes" (1)
    safe_households = df_vlh[df_vlh['vlh04'] == 1.0].copy()
    safe_households = safe_households.merge(df_nna[df_nna['nna01'] == 1.0], on='folio', how='inner')

    # Get the list of these households
    safe_folios = safe_households['folio'].unique()

    # Filter portad for these households and count interviewed persons per household
    portad_safe = df_portad[df_portad['folio'].isin(safe_folios)].copy()

    # Count the number of interviewed persons per household where "Feel safe at home?" is "Very safe"
    # Since we already filtered by safe_folios, all in portad_safe are from safe households
    count_per_household = portad_safe.groupby('folio').size().reset_index(name='count')

    # Calculate the average count across these households
    avg_count = count_per_household['count'].mean()

    return pd.DataFrame({"average": [avg_count]})