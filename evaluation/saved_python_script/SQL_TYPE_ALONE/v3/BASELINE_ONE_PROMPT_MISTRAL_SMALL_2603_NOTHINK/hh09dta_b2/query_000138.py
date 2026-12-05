import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households in Oaxaca (ent = 20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Merge with ii_ah on folio and ls
    merged = pd.merge(oaxaca_households, df_ah, on=['folio', 'ls'], how='inner')

    # Filter for households where HHM owns motor vehicle (ah03d = 1.0)
    motor_vehicle_owners = merged[merged['ah03d'] == 1.0]

    # Filter for households where money was paid in last 12 months (crh03_1 = 1.0)
    paid_last_12m = motor_vehicle_owners[motor_vehicle_owners['crh03_1'] == 1.0]

    # Calculate average of crh03_2 (Value money paid in pesos last 12 months), ignoring NaN
    avg_payment = paid_last_12m['crh03_2'].mean()

    return pd.DataFrame({"average_payment": [avg_payment]})