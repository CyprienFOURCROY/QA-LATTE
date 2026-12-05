import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge ii_ah with ii_portad on folio and ls to get edad and ent
    df_ah_portad = pd.merge(df_ah, df_portad, on=['folio', 'ls'], how='inner')

    # Filter households where HHM owns motor vehicle (ah03d == 1)
    motor_vehicle_yes = df_ah_portad[df_ah_portad['ah03d'] == 1]

    # Merge with ii_in to get in02a10 (Amount received directly Other Government Program)
    df_motor_in = pd.merge(motor_vehicle_yes, df_in, on='folio', how='inner')

    # Filter for Amount received directly Other Government Program > 0
    gov_program_yes = df_motor_in[df_motor_in['in02a10'] > 0]

    # Group by 'ent' (State) and calculate average 'edad' (Age Interviewed)
    grouped = gov_program_yes.groupby('ent')['edad'].agg(['mean', 'sum']).reset_index()
    grouped.columns = ['ent', 'avg_age', 'total_amount']

    # Sort by average age descending and take top 5 states
    top5_states = grouped.sort_values('avg_age', ascending=False).head(5)

    # Return the required columns
    result = top5_states[['ent', 'avg_age', 'total_amount']]

    return result