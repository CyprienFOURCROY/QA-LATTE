import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_crh = tables["ii_crh"]

    # Step 1: Calculate the average "Value money paid in pesos last 12 months"
    # computed over all households whose "How much money has the household paid in the last 12 months" is "Value"
    
    # Filter for households where "How much money has the household paid in the last 12 months" (crh03_1) is 'Value'
    payment_payers = df_crh[df_crh['crh03_1'] == 'Value']
    
    # Calculate the average "Value money paid in pesos last 12 months" (crh03_2) for this group
    avg_payment = payment_payers['crh03_2'].mean()

    # Step 2: Filter households based on the criteria
    
    # Condition A: "Last 12 months money owed credit/loans" (crh02_1) is "Value"
    df_filtered_A = df_crh[df_crh['crh02_1'] == 'Value'].copy()
    
    # Condition B: "Last 12 months money value in pesos owed credit/loans" (crh02_2) is greater than the calculated average
    df_filtered_B = df_filtered_A[df_filtered_A['crh02_2'] > avg_payment]

    # Step 3: Sort and select the top 5
    
    # Sort by "Last 12 months money value in pesos owed credit/loans" (crh02_2) descending
    result = df_filtered_B.sort_values(by='crh02_2', ascending=False).head(5)

    # Step 4: Select required output columns
    output_columns = [
        'folio',
        'crh02_1',
        'crh02_2',
        'crh03_1',
        'crh03_2'
    ]
    
    return result[output_columns]