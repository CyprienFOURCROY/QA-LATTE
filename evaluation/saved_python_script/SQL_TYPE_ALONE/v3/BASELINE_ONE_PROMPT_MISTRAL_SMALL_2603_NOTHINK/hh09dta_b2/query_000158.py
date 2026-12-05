import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Filter households where "Amount received directly Other Government Program" > 0
    gov_prog_mask = df_in['in02a10'] > 0
    gov_prog_households = df_in.loc[gov_prog_mask, 'folio']

    # Filter households where "HHM owns motor vehicle?" is "Yes" (1)
    motor_vehicle_mask = df_ah['ah03d'] == 1
    motor_vehicle_households = df_ah.loc[motor_vehicle_mask, 'folio']

    # Filter households where "Age Interviewed" > 18
    age_mask = df_portad['edad'] > 18
    age_households = df_portad.loc[age_mask, 'folio']

    # Find intersection of all three conditions
    valid_households = gov_prog_households[gov_prog_households.isin(motor_vehicle_households) & gov_prog_households.isin(age_households)]

    # Merge all relevant tables for these households
    result = df_portad[df_portad['folio'].isin(valid_households)]
    result = result.merge(df_in[df_in['folio'].isin(valid_households)], on='folio', how='left')
    result = result.merge(df_ah[df_ah['folio'].isin(valid_households)], on='folio', how='left')

    return result