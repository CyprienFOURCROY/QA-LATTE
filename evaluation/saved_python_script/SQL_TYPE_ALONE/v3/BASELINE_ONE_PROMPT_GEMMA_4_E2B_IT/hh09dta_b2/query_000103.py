import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_nna = tables["ii_nna"]

    # 1. Filter ii_ah for "HHM owns motor vehicle?" = Yes (ah03d = 1)
    df_ah_motor_vehicle = df_ah[df_ah['ah03d'] == 1]

    # 2. Filter ii_nna for "HHM owns/shares non-ag business" = Yes (nna01 = 1)
    df_nna_non_ag = df_nna[df_nna['nna01'] == 1]

    # 3. Join the filtered datasets on 'folio'
    merged_df = pd.merge(df_ah_motor_vehicle, df_nna_non_ag, on='folio', how='inner')

    # 4. Join with ii_portad to get the 'ent' (State)
    result_df = pd.merge(merged_df, df_portad[['folio', 'ent']], on='folio', how='inner')

    # 5. Group by State ('ent') and calculate the required metrics
    # Calculate the average of 'nna02' (Last 12 months number non-ag business owned/shared), ignoring missing values
    # Calculate the count of households
    
    summary = result_df.groupby('ent')['nna02'].agg(
        average_nna02='mean',
        household_count='count'
    ).reset_index()

    return summary