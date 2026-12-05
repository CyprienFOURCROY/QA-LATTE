import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # Access the relevant tables
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]
    
    # Filter households where 'Last 5 years HH: lost viv/neg natural disaster' is Yes (value 1)
    disaster_households = df_se[df_se['se01d'] == 1]
    
    # Merge with the expenses table to get the 'Expense in workers' (su237)
    merged = pd.merge(disaster_households, df_su, on='folio', how='inner')
    
    # Calculate the average expense in workers, ignoring missing values
    average_expense = merged['su237'].mean()
    
    # Calculate the total number of these households
    total_households = len(merged)
    
    # Return the result as a DataFrame
    return pd.DataFrame({
        "average_expense_in_workers": [average_expense],
        "total_households": [total_households]
    })