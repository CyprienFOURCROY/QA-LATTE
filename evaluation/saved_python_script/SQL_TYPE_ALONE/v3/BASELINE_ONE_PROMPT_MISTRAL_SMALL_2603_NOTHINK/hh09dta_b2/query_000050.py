import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]

    # Merge tables on 'folio' to connect portad and se tables
    merged_df = pd.merge(df_portad, df_se, on='folio', how='inner')

    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    # This corresponds to se01d == 1.0
    filtered_df = merged_df[merged_df['se01d'] == 1.0]

    # Calculate average "Expense in workers" (su237) ignoring missing values
    avg_expense_workers = filtered_df['su237'].mean()

    # Calculate total number of these households
    total_households = len(filtered_df)

    # Return results as a DataFrame
    return pd.DataFrame({
        'average_expense_workers': [avg_expense_workers],
        'total_households': [total_households]
    })