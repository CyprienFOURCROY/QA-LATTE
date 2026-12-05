import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    # 1. Merge ii_portad (State) and ii_crh (Debt)
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    df_merged = pd.merge(df_portad, df_crh, on='folio', how='inner')
    
    # 2. Merge with ii_se_enriched (Lost Crop status)
    df_final = pd.merge(df_merged, tables["ii_se_enriched"], on='folio', how='inner')
    
    # --- Calculate the required average ---
    
    # Subset for average calculation: Households whose "State" is "Oaxaca" (ent=20), ignoring missing values in crh04_2.
    df_oaxaca = df_final[df_final['ent'] == 20].copy()
    
    # Calculate the average "Value pesos total debts + interests" (crh04_2)
    average_debt = df_oaxaca['crh04_2'].mean()
    
    # --- Apply final filtering ---
    
    # Filter 1: State is Oaxaca (ent=20)
    df_oaxaca_filtered = df_final[df_final['ent'] == 20].copy()
    
    # Filter 2: "Last 5 years HH: lost total crop" is "Yes" (1) or "No" (3).
    # We check if the value is not NaN.
    df_oaxaca_filtered = df_oaxaca_filtered[df_oaxaca_filtered['se02ea_1'].notna()]
    
    # Filter 3: "Value pesos total debts + interests" (crh04_2) is greater than the calculated average.
    df_result = df_oaxaca_filtered[df_oaxaca_filtered['crh04_2'] > average_debt]
    
    # Select required columns: "Household ID" (folio), "Value pesos total debts + interests" (crh04_2), and "Last 5 years HH: lost total crop" (se02ea_1)
    result = df_result[['folio', 'crh04_2', 'se02ea_1']]
    
    return result