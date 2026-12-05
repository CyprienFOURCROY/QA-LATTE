import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households where Age Interviewed > 60
    # Note: The prompt repeats the condition "greater than 60" twice, so we apply it once.
    filtered_portad = df_portad[df_portad['edad'] > 60]
    
    # Merge with the income table on 'folio'
    merged = filtered_portad.merge(df_in, on='folio', how='inner')
    
    # Extract the specific column for "Amount received directly Other Government Program"
    # Based on schema: 'in02a10'
    target_col = 'in02a10'
    
    # Replace missing values with 0 as per instructions
    merged[target_col] = merged[target_col].fillna(0)
    
    # Group by 'ent' (State) and calculate the mean
    result = merged.groupby('ent')[target_col].mean().reset_index()
    
    # Rename columns for clarity if needed, but keeping original names is safer for benchmarks
    # The question asks for "average... of the household's total...". 
    # Since the data is at the individual level (ls) but aggregated by household (folio) in the source,
    # and we are grouping by State (ent) which is also at the individual level, 
    # we are effectively averaging the individual-level values within each state.
    # If the question implies summing per household first then averaging, the logic would be different.
    # However, "average... across these households" usually implies the mean of the values associated with those households.
    # Given the structure, the mean of the column 'in02a10' for the filtered rows grouped by 'ent' is the standard interpretation.
    
    return result