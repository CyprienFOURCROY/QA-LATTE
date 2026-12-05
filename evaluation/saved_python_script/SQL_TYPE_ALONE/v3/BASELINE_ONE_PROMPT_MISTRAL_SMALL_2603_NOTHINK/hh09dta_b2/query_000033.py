import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_ah = tables["ii_ah"]

    # Filter households where HHM owns living house (ah03a == 1)
    owns_house = df_ah[df_ah['ah03a'] == 1.0]

    # Filter households where Total debts + interests is "Value" (crh04_1 == 1)
    has_debt_value = df_crh[df_crh['crh04_1'] == 1.0]

    # Filter households where Value pesos total debts + interests > 5000 (crh04_2 > 5000)
    high_debt = has_debt_value[has_debt_value['crh04_2'] > 5000.0]

    # Merge the filtered dataframes to get households that meet all conditions
    merged = pd.merge(owns_house, high_debt, on='folio')

    # Merge with portad to get state and age information
    result = pd.merge(merged, df_portad, on=['folio', 'ls'])

    # Group by state and calculate average age
    avg_age_by_state = result.groupby('ent')['edad'].mean().reset_index()

    # Sort by average age descending and take top 5 states
    top_states = avg_age_by_state.sort_values('edad', ascending=False).head(5)

    return top_states