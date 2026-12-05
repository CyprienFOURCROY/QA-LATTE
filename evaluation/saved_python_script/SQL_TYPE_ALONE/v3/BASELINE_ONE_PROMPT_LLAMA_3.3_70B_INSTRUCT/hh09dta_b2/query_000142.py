import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Merge ii_portad and ii_su on 'folio'
    merged_df = pd.merge(df_portad, df_su, on='folio')

    # Filter households whose "HHM use a plot/land for showing/farming/vegetable" is "Yes"
    yes_households = merged_df[merged_df['su01'] == 1]

    # Compute average "Expense in chemical fertilizer" for Oaxaca households
    avg_fertilizer_expense = oaxaca_households.merge(df_su, on='folio')['su231'].mean(skipna=True)

    # Filter households whose "Expense in chemical fertilizer" is greater than the average
    filtered_households = yes_households[yes_households['su231'] > avg_fertilizer_expense]

    # Get the 10 households with the highest "Expense in chemical fertilizer"
    top_10_households = filtered_households.nlargest(10, 'su231')

    # Merge with ii_se to get all recorded information
    result = pd.merge(top_10_households, df_se, on='folio')

    return result