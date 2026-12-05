import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_in = tables["ii_in"]
    df_crh = tables["ii_crh"]
    df_nna = tables["ii_nna"]

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_su, on='folio', how='inner')
    merged = merged.merge(df_in, on='folio', how='inner')
    merged = merged.merge(df_crh, on='folio', how='inner')
    merged = merged.merge(df_nna, on='folio', how='inner')

    # Filter for "Total debts + interests" is "Value" (crh04_1 == 1)
    # and "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    # Note: The prompt asks to compute the average over households where nna01 is "No" (1), 
    # but the filter for the final list requires nna01 to be "Yes" (1).
    # Let's re-read carefully:
    # "List the households whose ... 'HHM owns/shares non-ag business' is 'Yes' ... 
    # and whose 'Value pesos total debts + interests' is greater than the average ... 
    # (computed over all households whose 'Total debts + interests' is 'Value' and whose 
    # 'HHM owns/shares non-ag business' is 'No'; ignoring missing values)."
    
    # So:
    # 1. Define the reference group: crh04_1 == 1 AND nna01 == 2 (No)
    # 2. Calculate the average of crh04_2 for this reference group (ignoring NaN)
    # 3. Filter the main group: crh04_1 == 1 AND nna01 == 1 (Yes)
    # 4. Keep only those where crh04_2 > average
    
    # Reference group: Total debts is Value (1) AND owns non-ag business is No (2)
    ref_group = merged[(merged['crh04_1'] == 1) & (merged['nna01'] == 2)]
    
    # Calculate average of crh04_2 for reference group, ignoring NaN
    avg_debts = ref_group['crh04_2'].mean()
    
    # Target group: Total debts is Value (1) AND owns non-ag business is Yes (1)
    target_group = merged[(merged['crh04_1'] == 1) & (merged['nna01'] == 1)]
    
    # Filter target group where crh04_2 > avg_debts
    result = target_group[target_group['crh04_2'] > avg_debts]
    
    # Select required columns: Household ID (folio), Value pesos total debts + interests (crh04_2), HHM owns/shares non-ag business (nna01)
    result = result[['folio', 'crh04_2', 'nna01']]
    
    return result