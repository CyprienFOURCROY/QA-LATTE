import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    
    # Filter households where "Last 5 years HH: lost viv/neg natural disaster" is "Yes"
    lost_viv_mask = df_portad.merge(df_su, on="folio")["se01d"] == 1
    
    # Calculate the average "Expense in workers" for these households
    avg_expense_workers = df_portad.merge(df_su, on="folio").loc[lost_viv_mask, "su237"].mean()
    
    # Count the total number of these households
    total_households = lost_viv_mask.sum()
    
    return pd.DataFrame({
        "average_expense_workers": [avg_expense_workers],
        "total_households": [total_households]
    })