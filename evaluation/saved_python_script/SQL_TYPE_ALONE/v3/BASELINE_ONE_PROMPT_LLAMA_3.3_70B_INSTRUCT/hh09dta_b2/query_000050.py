import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    filtered_df_se = df_se[df_se['se01d'] == 1.0]

    # Merge the filtered df_se with df_su on 'folio'
    merged_df = pd.merge(filtered_df_se, df_su, on='folio', how='inner')

    # Calculate the average "Expense in workers" (su237) ignoring missing values
    avg_expense_workers = merged_df['su237'].mean(skipna=True)

    # Calculate the total number of these households
    total_households = len(merged_df['folio'].unique())

    # Return the results as a pandas DataFrame
    return pd.DataFrame({
        "average_expense_workers": [avg_expense_workers],
        "total_households": [total_households]
    })