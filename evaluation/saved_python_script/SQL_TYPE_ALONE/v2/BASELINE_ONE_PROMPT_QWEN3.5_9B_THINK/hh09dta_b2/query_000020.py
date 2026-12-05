import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    df_inr = tables["ii_inr"]
    
    # Merge tables on folio
    df_merged = pd.merge(df_portad, df_crh, on='folio', how='inner')
    df_merged = pd.merge(df_merged, df_inr, on='folio', how='inner')
    
    # Filter conditions
    # inr02a == 1 (Yes)
    # crh02_1 == 1 (Value)
    mask = (df_merged['inr02a'].notna() & (df_merged['inr02a'] == 1)) & \
           (df_merged['crh02_1'].notna() & (df_merged['crh02_1'] == 1))
    df_filtered = df_merged[mask]
    
    # Calculate global average of crh04_2 for these households
    # Ignore missing values
    global_avg_debt = df_filtered['crh04_2'].mean()
    
    # Filter households where crh04_2 > global_avg_debt
    # Ignore missing values for comparison
    mask_high = df_filtered['crh04_2'].notna() & (df_filtered['crh04_2'] > global_avg_debt)
    df_high_debt = df_filtered[mask_high]
    
    # Group by State (ent)
    # Calculate average crh04_2 per State
    group_avg = df_high_debt.groupby('ent')['crh04_2'].mean()
    
    # Sort descending and take top 5
    top_5 = group_avg.sort_values(ascending=False).head(5)
    
    # Convert to DataFrame
    result_df = top_5.reset_index()
    result_df.columns = ['state', 'avg_debt']
    
    return result_df