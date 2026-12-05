import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Step 1: Filter ii_crh for households where "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1.0)
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1.0]

    # Step 2: Merge the filtered data with ii_su on 'folio'
    merged_df = pd.merge(df_crh_filtered[['folio']], df_su[['folio', 'su01', 'su237']], on='folio', how='inner')

    # Step 3: Filter for households where "HHM use a plot/land for showing/farming/vegetable" (su01) is present (not NaN)
    merged_df_filtered = merged_df.dropna(subset=['su01'])

    # Step 4: Group by su01 and calculate the average "Expense in workers" (su237)
    average_expenses = merged_df_filtered.groupby('su01')['su237'].mean().reset_index()

    # Step 5: Sort the results from the highest to the lowest average "Expense in workers"
    result = average_expenses.sort_values(by='su237', ascending=False)

    return result