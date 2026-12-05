import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]

    # Filter households where "Last 12 months money owed credit/loans" (crh02_1) is "Value" (1)
    # We assume 'Value' corresponds to 1 based on the metadata: "1: Value"
    mask_debt_value = df_crh['crh02_1'] == 1.0
    
    # Filter for households that have a valid debt value (crh02_2 is not NaN)
    # The question asks for the average of "Last 12 months money value in pesos owed credit/loans"
    # ignoring missing values. So we filter rows where crh02_2 is not null.
    mask_debt_not_null = df_crh['crh02_2'].notna()
    
    # Combine conditions: crh02_1 == 1 AND crh02_2 is not null
    valid_rows = df_crh[mask_debt_value & mask_debt_not_null]
    
    # Merge with portad to get the 'ent' (State) column
    # We need to ensure we are matching on 'folio'
    merged = valid_rows.merge(df_portad[['folio', 'ent']], on='folio', how='inner')
    
    # Group by State ('ent') and calculate the average of 'crh02_2' and count
    # The question asks for the top 5 states with the highest average debt value
    # among those meeting the criteria (avg >= 2000).
    
    group_stats = merged.groupby('ent').agg({
        'crh02_2': 'mean',
        'folio': 'count'
    }).reset_index()
    
    # Rename columns for clarity
    group_stats.columns = ['state_code', 'avg_debt', 'household_count']
    
    # Filter for average debt >= 2000
    filtered_stats = group_stats[group_stats['avg_debt'] >= 2000]
    
    # Sort by average debt descending
    filtered_stats = filtered_stats.sort_values(by='avg_debt', ascending=False)
    
    # Select top 5
    top_5 = filtered_stats.head(5)
    
    # The question asks for "Which 5 values of State". The schema gives 'ent' as float32 codes.
    # The metadata provides the mapping. However, the output usually expects the raw values from the schema
    # unless specified otherwise. The prompt asks for "values of State".
    # Given the schema has 'ent' as float32, I will return the codes.
    # If the benchmark expects the text labels, it would usually specify or provide a mapping table.
    # Based on "Use ONLY columns present in the schema", I must use 'ent'.
    
    # Reorder columns to match typical expectations: State, Average, Count
    result_df = top_5[['state_code', 'avg_debt', 'household_count']]
    result_df.columns = ['ent', 'avg_debt', 'household_count']
    
    return result_df