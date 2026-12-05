import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Calculate average age in Oaxaca
    avg_age_oaxaca = oaxaca_households['edad'].mean()

    # Filter households where HHM owns motor vehicle (ah03d == 1.0)
    owns_motor_vehicle = df_ah[df_ah['ah03d'] == 1.0]

    # Merge with portad to get age information
    merged = pd.merge(
        owns_motor_vehicle,
        df_portad,
        on=['folio', 'ls'],
        how='inner'
    )

    # Filter for age less than average age in Oaxaca
    result = merged[merged['edad'] < avg_age_oaxaca]

    # Return all columns from all tables for these households
    # Get all unique folios from result
    result_folios = result['folio'].unique()

    # Filter all tables for these folios
    final_portad = df_portad[df_portad['folio'].isin(result_folios)]
    final_ah = df_ah[df_ah['folio'].isin(result_folios)]
    final_nna = tables["ii_nna"][tables["ii_nna"]['folio'].isin(result_folios)]
    final_vlh = tables["ii_vlh"][tables["ii_vlh"]['folio'].isin(result_folios)]

    # Merge all tables on folio and ls where applicable
    temp = pd.merge(
        final_portad,
        final_nna,
        on='folio',
        how='left'
    )

    temp2 = pd.merge(
        temp,
        final_ah,
        on=['folio', 'ls'],
        how='left'
    )

    final_result = pd.merge(
        temp2,
        final_vlh,
        on='folio',
        how='left'
    )

    return final_result