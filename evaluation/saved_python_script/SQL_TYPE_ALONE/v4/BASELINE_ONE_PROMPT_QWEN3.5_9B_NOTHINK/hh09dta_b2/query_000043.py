import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_se = tables["ii_se"]
    df_crh = tables["ii_crh"]

    # Merge all tables on 'folio'
    df = df_portad.merge(df_vlh, on='folio', how='inner')
    df = df.merge(df_se, on='folio', how='inner')
    df = df.merge(df_crh, on='folio', how='inner')

    # Identify columns
    # "Do you know family/friend who has been assaulted house/business in the last 12 months?" -> vlh10b
    # "Saved" -> se05_1i
    # "Total debts + interests" -> crh04_1
    # "Value pesos total debts + interests" -> crh04_2

    col_assaulted = 'vlh10b'
    col_saved = 'se05_1i'
    col_debt_flag = 'crh04_1'
    col_debt_value = 'crh04_2'

    # Step 1: Compute the average debt value for ALL households where debt_flag == 'Value'
    # ignoring missing values in the value column
    mask_debt_value = df[col_debt_flag] == 'Value'
    avg_debt_overall = df.loc[mask_debt_value, col_debt_value].mean()

    # Step 2: Filter households based on the complex condition
    # 1. vlh10b == 'Yes'
    # 2. se05_1i == 9
    # 3. crh04_1 == 'Value'
    # 4. crh04_2 > avg_debt_overall (computed in step 1)
    # Note: The prompt says "ignoring missing values" for the average calculation, which we did.
    # For the filtering, we assume standard equality checks. If a value is NaN, it won't equal 'Yes' or 9.
    
    mask_assaulted_yes = df[col_assaulted] == 'Yes'
    mask_saved_9 = df[col_saved] == 9
    mask_debt_flag_value = df[col_debt_flag] == 'Value'
    mask_debt_value_high = df[col_debt_value] > avg_debt_overall

    mask_final = mask_assaulted_yes & mask_saved_9 & mask_debt_flag_value & mask_debt_value_high

    df_filtered = df[mask_final]

    # Group by the combination of "Do you know family/friend who has been assaulted house/business in the last 12 months?" (vlh10b)
    # and "Saved" (se05_1i)
    # Calculate average of "Value pesos total debts + interests" (crh04_2) and count
    result = df_filtered.groupby([col_assaulted, col_saved])[col_debt_value].agg(['mean', 'count']).reset_index()
    
    # Rename columns to match expected output format (though the prompt doesn't specify exact names, standard practice is descriptive)
    # The prompt asks: "what is the average ... and the number ..."
    # Let's name them clearly.
    result.columns = ['Do you know family/friend who has been assaulted house/business in the last 12 months?', 'Saved', 'average_Value pesos total debts + interests', 'number_of_households']

    return result