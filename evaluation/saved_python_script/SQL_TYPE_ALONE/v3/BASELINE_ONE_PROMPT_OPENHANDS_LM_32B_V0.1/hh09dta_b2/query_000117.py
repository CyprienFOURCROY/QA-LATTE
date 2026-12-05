import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households that have a value for "Last 12 months money owed credit/loans"
    filtered_df = df_crh[df_crh['crh02_1'] == 1]
    
    # Calculate the average "Last 12 months money value in pesos owed credit/loans"
    avg_debt = filtered_df['crh02_2'].mean()
    
    # Filter households with debt greater than the average
    high_debt_df = filtered_df[filtered_df['crh02_2'] > avg_debt]
    
    # Merge with portad to get state information
    merged_df = high_debt_df.merge(df_portad[['folio', 'ent']], on='folio')
    
    # Sort by debt amount in descending order and select top 10
    result_df = merged_df.sort_values(by='crh02_2', ascending=False).head(10)
    
    # Select required columns
    final_result = result_df[['folio', 'ent', 'crh02_2']]
    
    # Rename columns for clarity
    final_result.columns = ['Household ID', 'State', 'Last 12 months money value in pesos owed credit/loans']
    
    return final_result