import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter for State = Jalisco (ent = 14)
    jalisco_portad = df_portad[df_portad['ent'] == 14.0]

    # Merge with ii_crh on folio
    merged_crh = pd.merge(jalisco_portad, df_crh, on='folio', how='inner')

    # Filter for "Do not have savings" (crh01_1a == 1.0)
    no_savings = merged_crh[merged_crh['crh01_1a'] == 1.0]

    # Filter for "Do not have debts" (crh03_1 == 3.0)
    no_debts = no_savings[no_savings['crh03_1'] == 3.0]

    # Merge with ii_ah on folio and ls
    merged_ah = pd.merge(no_debts, df_ah, on=['folio', 'ls'], how='inner')

    # Filter for "HHM owns motor car?" (ah03d1 == 1.0)
    motor_car_owners = merged_ah[merged_ah['ah03d1'] == 1.0]

    # Count households with motor car ownership
    household_counts = motor_car_owners['folio'].value_counts().reset_index()
    household_counts.columns = ['folio', 'count']

    # Count number of such households
    num_households = len(household_counts)

    # Create result DataFrame
    result = pd.DataFrame({
        'household_id': household_counts['folio'],
        'count_per_household': household_counts['count'],
        'total_households': [num_households] * len(household_counts)
    })

    return result.sort_values('count_per_household', ascending=False)