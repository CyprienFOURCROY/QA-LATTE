import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns other house/building (ah03b == 1.0)
    owns_other_house = df_ah[df_ah['ah03b'] == 1.0]

    # Filter households where "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1.0)
    has_debt_value = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with portad to get folio
    merged = pd.merge(owns_other_house, has_debt_value, on='folio', how='inner')

    # Calculate average "Last 12 months money value in pesos owed credit/loans" for households where:
    # - HHM owns motor car (ah03d1 == 1.0)
    # - "Last 12 months money owed credit/loans" is "Value" (crh02_1 == 1.0)
    motor_car_owners = df_ah[df_ah['ah03d1'] == 1.0]
    motor_car_debt = pd.merge(motor_car_owners, df_crh[df_crh['crh02_1'] == 1.0], on='folio', how='inner')
    avg_debt_value = motor_car_debt['crh02_2'].mean()

    # Filter merged dataframe for households where:
    # - "Last 12 months money value in pesos owed credit/loans" > avg_debt_value
    # - "Value other house" > 0
    result = merged[
        (merged['crh02_2'] > avg_debt_value) &
        (merged['ah04b_2'] > 0)
    ]

    # Select required columns
    output = result[['folio', 'crh02_2', 'ah04b_2']].rename(columns={
        'folio': 'Household ID',
        'crh02_2': 'Last 12 months money value in pesos owed credit/loans',
        'ah04b_2': 'Value other house'
    })

    return output