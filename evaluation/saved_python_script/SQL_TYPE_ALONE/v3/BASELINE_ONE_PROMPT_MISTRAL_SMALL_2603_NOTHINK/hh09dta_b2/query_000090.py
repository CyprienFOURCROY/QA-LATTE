import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # This corresponds to crh02_1 == 1
    households_with_debt = df_crh[df_crh['crh02_1'] == 1.0]

    # Merge with ii_su to get "HHM use a plot/land for showing/farming/vegetable" (su01)
    merged = pd.merge(households_with_debt, df_su, on='folio', how='inner')

    # Filter out rows where su01 is missing (NaN)
    merged = merged[merged['su01'].notna()]

    # Group by su01 and calculate average "Expense in workers" (su237)
    result = merged.groupby('su01')['su237'].mean().reset_index()

    # Sort by average expense in workers from highest to lowest
    result = result.sort_values('su237', ascending=False)

    return result