import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]
    df_vlh = tables["ii_vlh"]

    # Filter households where HHM owns motor car (ah03d1 == 1)
    motor_car_owners = df_ah[df_ah['ah03d1'] == 1.0]

    # Filter households where HHM owns/shares non-ag business (nna01 == 1)
    non_ag_business_owners = df_nna[df_nna['nna01'] == 1.0]

    # Filter households where District gather gangs/factions is Yes (vlh01b == 1)
    gangs_factions = df_vlh[df_vlh['vlh01b'] == 1.0]

    # Merge these three conditions
    merged = motor_car_owners.merge(non_ag_business_owners, on='folio', how='inner')
    merged = merged.merge(gangs_factions, on='folio', how='inner')

    # Get the folio of these households
    selected_folios = merged['folio']

    # Filter crh table for these folios
    crh_filtered = df_crh[df_crh['folio'].isin(selected_folios)]

    # Calculate average "Value pesos total debts + interests" (crh04_2) over all households (ignoring missing values)
    overall_avg = crh_filtered['crh04_2'].mean()

    # Filter households where crh04_2 >= overall_avg
    filtered_crh = crh_filtered[crh_filtered['crh04_2'] >= overall_avg]

    # Merge with portad to get state information
    result = filtered_crh.merge(df_portad, on='folio', how='inner')

    # Group by state and count number of households, also calculate average crh04_2
    grouped = result.groupby('ent').agg(
        count=('folio', 'count'),
        avg_debt=('crh04_2', 'mean')
    ).reset_index()

    # Sort by count descending and take top 5
    top5 = grouped.sort_values('count', ascending=False).head(5)

    # Prepare the final output
    output = pd.DataFrame({
        'state_code': top5['ent'],
        'count': top5['count'],
        'avg_debt': top5['avg_debt']
    })

    return output