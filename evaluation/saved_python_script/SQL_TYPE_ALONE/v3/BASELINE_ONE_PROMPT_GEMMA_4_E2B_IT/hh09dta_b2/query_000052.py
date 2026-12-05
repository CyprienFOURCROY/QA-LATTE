import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]
    df_nna_enriched = tables["ii_nna_enriched"]

    # 1. Identify the group for calculating the average (Denominator)
    # Condition A: "Total debts + interests" is "Value" (crh04_1 == 1)
    # Condition B: "HHM owns/shares non-ag business" is "No" (nna01 == 2)
    
    df_avg_group = df_crh[df_crh['crh04_1'] == 1].merge(
        df_nna_enriched[df_nna_enriched['nna01'] == 2], 
        on='folio', 
        how='inner'
    )
    
    # Calculate the average "Value pesos total debts + interests" (crh04_2), ignoring missing values
    average_crh04_2 = df_avg_group['crh04_2'].mean()

    # Handle case where average might be NaN (if the group is empty or all values are NaN)
    if pd.isna(average_crh04_2):
        # If the average cannot be computed, no households can satisfy the condition
        return pd.DataFrame({
            'folio': [],
            'Value pesos total debts + interests': [],
            'HHM owns/shares non-ag business': []
        })

    # 2. Identify the final result group (Numerator)
    # Condition A: "Total debts + interests" is "Value" (crh04_1 == 1)
    # Condition B: "HHM owns/shares non-ag business" is "Yes" (nna01 == 1)
    
    df_result_group = df_crh[df_crh['crh04_1'] == 1].merge(
        df_nna_enriched[df_nna_enriched['nna01'] == 1], 
        on='folio', 
        how='inner'
    )
    
    # Filter where "Value pesos total debts + interests" (crh04_2) is greater than the calculated average
    df_final = df_result_group[df_result_group['crh04_2'] > average_crh04_2]
    
    # Select required columns
    result = df_final[['folio', 'crh04_2', 'nna01']].copy()
    
    return result