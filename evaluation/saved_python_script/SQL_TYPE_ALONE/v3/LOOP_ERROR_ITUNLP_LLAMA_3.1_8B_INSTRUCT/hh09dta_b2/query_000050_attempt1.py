import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_in = tables["ii_in"]

    # Filter households whose "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    filtered_df = df_se[df_se["se01d"] == 1]

    # Merge the filtered households with the ii_in table
    merged_df = pd.merge(filtered_df, df_in, on="folio")

    # Compute the average "Expense in workers" (su237) ignoring missing values
    avg_expense_workers = merged_df["su237"].dropna().mean()

    # Return the average expense workers as a one-row DataFrame
    return pd.DataFrame({"average_expense_workers": [avg_expense_workers]})

# Example usage:
tables = {
    "ii_portad": pd.DataFrame({
        "folio": ["000010AP00", "000010BP03", "000020AP00"],
        "ls": ["02", "01", "02"],
        "rel": [20.0, 20.0, 20.0]
    }),
    "ii_se": pd.DataFrame({
        "folio": ["000010AP00", "000010BP03", "000020AP00"],
        "se01d": [1, 3, 1],
        "su237": [10.0, np.nan, 20.0]
    }),
    "ii_in": pd.DataFrame({
        "folio": ["000010AP00", "000010BP03", "000020AP00"],
        "su237": [np.nan, 15.0, np.nan]
    })
}

result = run_query(tables)
print(result)