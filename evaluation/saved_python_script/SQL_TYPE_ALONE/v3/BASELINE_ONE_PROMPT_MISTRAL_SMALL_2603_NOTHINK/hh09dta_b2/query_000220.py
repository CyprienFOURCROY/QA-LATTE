import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Filter households where HHM owns motor vehicle (ah03d == 1)
    owns_motor_vehicle = df_ah[df_ah['ah03d'] == 1.0]

    # Filter households where someone knows family/friend robbed in last 5 years (vlh08a == 1)
    knows_robbed = df_vlh[df_vlh['vlh08a'] == 1.0]

    # Get unique folio values for both conditions
    hh_owns_motor = set(owns_motor_vehicle['folio'].unique())
    hh_knows_robbed = set(knows_robbed['folio'].unique())

    # Find intersection of households meeting both conditions
    common_households = hh_owns_motor & hh_knows_robbed

    # Return count as a DataFrame
    result_df = pd.DataFrame({"total_households": [len(common_households)]})

    return result_df