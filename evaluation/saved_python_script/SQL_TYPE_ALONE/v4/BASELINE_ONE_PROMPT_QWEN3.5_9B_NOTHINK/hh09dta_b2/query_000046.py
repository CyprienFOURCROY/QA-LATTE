import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_ah = tables["ii_ah"]
    df_crh = tables["ii_crh"]
    
    # Merge all tables on 'folio'
    merged = df_portad.merge(df_nna, on='folio', how='inner')
    merged = merged.merge(df_ah, on='folio', how='inner')
    merged = merged.merge(df_crh, on='folio', how='inner')
    
    # Filter conditions:
    # 1. "HHM use a plot/land for showing/farming/vegetable" is "Yes" -> su01 == 1
    # 2. "Last 12 months number non-ag business owned/shared" is at least 1 -> nna02 >= 1
    # 3. "Value motor car?" is 1 -> ah04d1_1 == 1
    # 4. "Total debts + interests" is "Value" -> crh04_1 == 1
    
    mask = (
        (merged['su01'] == 1) &
        (merged['nna02'] >= 1) &
        (merged['ah04d1_1'] == 1) &
        (merged['crh04_1'] == 1)
    )
    
    filtered_df = merged[mask].copy()
    
    # Calculate average of "Value pesos total debts + interests" (crh04_2) ignoring NaN
    avg_debts = filtered_df['crh04_2'].dropna().mean()
    
    # Filter households where crh04_2 > avg_debts
    final_df = filtered_df[filtered_df['crh04_2'] > avg_debts].copy()
    
    # Select required columns and reset index to maintain original order relative to the filtered set
    # The question asks for the first 10 in the "original order of the data". 
    # Since we filtered and then filtered again, the order is preserved from the initial merge/filter sequence.
    result = final_df[['folio', 'crh04_2']].head(10).reset_index(drop=True)
    
    return result