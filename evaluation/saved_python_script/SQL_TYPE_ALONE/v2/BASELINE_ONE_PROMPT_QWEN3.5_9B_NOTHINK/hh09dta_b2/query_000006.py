import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Map column names based on schema
    # "Amount received directly Other Government Program" -> in02a10
    # "Age Interviewed" -> edad
    # "Last 12 months received Liconsa Milk?" -> in03a
    
    # Step 1: Filter df_portad for Age >= 18
    df_portad_filtered = df_portad[df_portad['edad'] >= 18]
    
    # Step 2: Filter df_in for Liconsa Milk = "No" (value 3)
    # Note: The sample shows 'in03a' as 1.0 or 3.0. We treat 3 as No.
    df_in_filtered = df_in[df_in['in03a'] == 3.0]
    
    # Step 3: Calculate the average "Amount received directly Other Government Program" (in02a10)
    # over households in df_in_filtered that also have in02a10 > 0
    avg_amount = df_in_filtered[df_in_filtered['in02a10'] > 0]['in02a10'].mean()
    
    # Step 4: Filter df_in for:
    # 1. in02a10 > 0
    # 2. in02a10 > avg_amount
    df_in_final = df_in_filtered[(df_in_filtered['in02a10'] > 0) & (df_in_filtered['in02a10'] > avg_amount)]
    
    # Step 5: Merge with df_portad_filtered on 'folio' to get 'edad' (though we already filtered by age)
    # Actually, the condition "Age Interviewed is at least 18" applies to the final selection.
    # Since we merged the logic, we just need to ensure the resulting rows satisfy the age condition.
    # The df_in_final contains folios. We need to check if the corresponding person in portad is >= 18.
    # However, the question implies we are selecting households. The age condition is likely on the individual
    # who reported or the head of household. Given the schema, 'edad' is per individual.
    # The prompt asks for "households... whose ... Age Interviewed is at least 18".
    # This implies we filter the individuals first, then aggregate or select households.
    # But the amount is at the household level (in table ii_in).
    # Let's assume the condition applies to the individual record in ii_portad that links to the household.
    # Since ii_in has one row per household (implied by unique folio in sample), and ii_portad has multiple per household?
    # Wait, N_ROWS for both is 9092. This suggests a 1-to-1 relationship or one record per household per table.
    # If 1-to-1, we can merge directly.
    
    # Let's merge df_in_final with df_portad_filtered on 'folio'
    merged_df = df_in_final.merge(df_portad_filtered[['folio', 'edad']], on='folio', how='inner')
    
    # Filter again to be absolutely sure (redundant but safe)
    merged_df = merged_df[merged_df['edad'] >= 18]
    
    # Select the top 10 households with highest "Amount received directly Other Government Program"
    top_10 = merged_df.nlargest(10, 'in02a10')[['folio', 'in02a10']]
    
    # Rename columns to match request: "Household ID" and "Amount received directly Other Government Program"
    result_df = top_10.rename(columns={'folio': 'Household ID', 'in02a10': 'Amount received directly Other Government Program'})
    
    return result_df