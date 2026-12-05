import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_su = tables["ii_su"]

    # Filter households where "Last 12 months HHM produce/sell dairy food" is "Yes" (1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Filter households where "State" is "Oaxaca" (20)
    oaxaca_households = df_portad[df_portad['ent'] == 20.0]

    # Filter households where "HHM use a plot/land for showing/farming/vegetable" is "Yes" (1)
    farming_households = df_su[df_su['su01'] == 1.0]

    # Merge the three conditions
    merged = dairy_producers.merge(oaxaca_households, on='folio').merge(farming_households, on='folio')

    # Group by state and count households
    state_counts = merged.groupby('ent').size().reset_index(name='household_count')

    # For each state, count households with recorded "Expense in chemical fertilizer" (su231 > 0 or not NaN)
    def count_fertilizer_expense(group):
        return group[group['su231'].notna() & (group['su231'] > 0)].shape[0]

    fertilizer_counts = merged.groupby('ent').apply(count_fertilizer_expense).reset_index(name='fertilizer_household_count')

    # Merge counts
    result = state_counts.merge(fertilizer_counts, on='ent')

    return result