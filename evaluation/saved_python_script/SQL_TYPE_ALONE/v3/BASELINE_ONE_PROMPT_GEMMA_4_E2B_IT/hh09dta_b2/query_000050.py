import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes" (se02da_1 == 1)
    df_disaster_loss = df_se[df_se['se02da_1'] == 1].copy()

    # Merge with ii_su to get 'Expense in workers' (su237)
    df_merged = pd.merge(df_disaster_loss, df_su, on='folio', how='inner')

    # Calculate the average "Expense in workers" (su237), ignoring missing values
    average_expense_workers = df_merged['su237'].mean()

    # Calculate the total number of these households
    count_households = df_merged.shape[0]

    return pd.DataFrame(
        {"average_expense_workers": [average_expense_workers],
         "total_households": [count_households]}
    )