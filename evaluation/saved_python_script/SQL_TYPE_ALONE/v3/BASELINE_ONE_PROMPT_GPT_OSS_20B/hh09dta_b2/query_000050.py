import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_se = tables["ii_se"]
    df_su = tables["ii_su"]
    # Filter households where lost viv/neg natural disaster is Yes (value 1)
    df_filtered = df_se[df_se["se02da_1"] == 1]
    # Merge with su table on folio
    df_merged = pd.merge(df_filtered, df_su, on="folio", how="inner")
    # Compute average of su237 ignoring NaN
    avg_expense = df_merged["su237"].mean(skipna=True)
    # Count unique households
    total_households = df_filtered["folio"].nunique()
    return pd.DataFrame(
        {"average_expense_workers": [avg_expense], "total_households": [total_households]}
    )