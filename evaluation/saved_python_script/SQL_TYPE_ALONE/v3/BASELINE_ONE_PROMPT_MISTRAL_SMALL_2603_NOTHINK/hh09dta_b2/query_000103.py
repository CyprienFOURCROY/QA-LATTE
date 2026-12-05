import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # Filter households where HHM owns motor vehicle (ah03d == 1.0)
    motor_vehicle_owners = df_ah[df_ah['ah03d'] == 1.0]

    # Filter households where HHM owns/shares non-ag business (nna01 == 1.0)
    non_ag_business_owners = df_nna[df_nna['nna01'] == 1.0]

    # Merge the two filtered DataFrames on 'folio' and 'ls'
    merged = pd.merge(motor_vehicle_owners, non_ag_business_owners, on=['folio', 'ls'])

    # Merge with portad to get state information
    merged = pd.merge(merged, df_portad, on=['folio', 'ls'])

    # Calculate average nna02 (ignoring missing values) and count of households per state
    result = merged.groupby('ent').agg(
        avg_nna02=('nna02', lambda x: x.dropna().mean()),
        count=('folio', 'size')
    ).reset_index()

    # Rename 'ent' to 'state' for clarity
    result = result.rename(columns={'ent': 'state'})

    return result