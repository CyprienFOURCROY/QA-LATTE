import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_su = tables["ii_su"]

    # Filter households whose "Last 12 months money owed credit/loans" is "Value"
    df_crh_filtered = df_crh[df_crh['crh02_1'] == 1]

    # Merge the two dataframes on 'folio'
    df_merged = pd.merge(df_crh_filtered, df_su, on='folio')

    # Group by "HHM use a plot/land for showing/farming/vegetable" and calculate the average "Expense in workers"
    df_grouped = df_merged.groupby('su01')['su237'].mean().reset_index()

    # Drop rows with missing values
    df_grouped = df_grouped.dropna()

    # Sort the result from highest to lowest average "Expense in workers"
    df_grouped = df_grouped.sort_values(by='su237', ascending=False)

    return df_grouped