import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]
    
    # Filter households that use a plot/land for showing/farming/vegetable and do not own/share non-ag business
    filtered_households = df_portad.merge(df_nna, on='folio')
    filtered_households = filtered_households[(filtered_households['su01'] == 1) & (filtered_households['nna01'] == 2)]
    
    # Merge with su table to get expenses
    merged_df = filtered_households.merge(df_su, on='folio')
    
    # Calculate average expense in workers per state
    result = merged_df.groupby('ent')['su237'].agg(['mean', 'count']).reset_index()
    
    # Filter states with average expense in workers >= 2000 and count >= 50
    result = result[(result['mean'] >= 2000) & (result['count'] >= 50)]
    
    # Sort by mean in descending order
    result = result.sort_values(by='mean', ascending=False)
    
    # Rename columns for clarity
    result.columns = ['state', 'average_expense_workers', 'number_of_households']
    
    return result