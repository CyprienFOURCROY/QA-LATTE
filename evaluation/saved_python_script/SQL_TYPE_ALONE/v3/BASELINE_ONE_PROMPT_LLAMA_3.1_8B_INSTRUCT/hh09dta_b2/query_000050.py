import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    filtered_df = df_se[df_se["se01d"] == 1]

    # Merge the filtered households with the ii_in table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Compute the average "Expense in workers" (ignoring missing values)
    average_expense = merged_df["su237"].dropna().mean()

    # Return the average expense as a one-row DataFrame
    return pd.DataFrame({"average_expense": [average_expense]})

# Example usage:
tables = {
    "ii_portad": pd.DataFrame(...),  # Replace with actual data
    "ii_se": pd.DataFrame(...),  # Replace with actual data
    "ii_in": pd.DataFrame(...),  # Replace with actual data
}

result = run_query(tables)