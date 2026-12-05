import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # In df_crh, this corresponds to column 'crh02_1' having value 1
    mask_credit_value = df_crh['crh02_1'] == 1
    
    # Filter households where "HHM use a plot/land for showing/farming/vegetable" is not missing
    # In df_su, this corresponds to column 'su01'. We need to exclude NaN values.
    # The question asks for "each value of ... occurring among these households", implying we only consider rows where su01 is present.
    mask_su01_present = df_su['su01'].notna()
    
    # Combine masks
    combined_mask = mask_credit_value & mask_su01_present
    
    # Get the folios that satisfy the condition
    valid_folios = df_crh.loc[combined_mask, 'folio'].unique()
    
    # Filter df_su to only include these valid folios
    df_su_filtered = df_su[df_su['folio'].isin(valid_folios)]
    
    # Group by 'su01' and calculate the mean of 'su237' (Expense in workers)
    # Ignoring missing values is the default behavior for mean()
    result = df_su_filtered.groupby('su01')['su237'].mean().reset_index()
    result.columns = ['HHM_use_plot_land', 'average_expense_workers']
    
    # Sort from highest to lowest average
    result = result.sort_values(by='average_expense_workers', ascending=False)
    
    return result