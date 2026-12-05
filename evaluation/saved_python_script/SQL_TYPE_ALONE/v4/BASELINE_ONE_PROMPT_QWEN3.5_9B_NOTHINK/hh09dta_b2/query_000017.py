import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    df_nna = tables["ii_nna"]
    df_in = tables["ii_in"]

    # Filter 1: HHM owns/shares non-ag business is "Yes" (nna01 == 1)
    # Filter 2: # Total plots/pieces of land is at least 1 (su03 >= 1)
    # Filter 3: Last 12 months amount received scholarship not progresa? is "Value in pesos" (in01b_1 == 1)
    
    # Start with the most granular table containing all filters
    # We join on 'folio'
    
    # First, apply filters on df_nna and df_su and df_in
    # Note: The sample data shows many NaNs, so we must be careful with boolean indexing.
    # We assume the condition "at least 1" implies su03 >= 1. If su03 is NaN, it's not >= 1.
    
    # Create a mask for the conditions
    mask_nna = df_nna['nna01'] == 1.0
    mask_su = df_su['su03'] >= 1.0
    mask_in = df_in['in01b_1'] == 1.0
    
    # Merge the tables to combine conditions
    # We can merge sequentially or all at once. Given the size (9092 rows), sequential is fine.
    
    # Merge nna and su
    temp_df = df_nna.merge(df_su, on='folio', how='inner')
    temp_df = temp_df[mask_nna & mask_su]
    
    # Merge with in
    final_df = temp_df.merge(df_in, on='folio', how='inner')
    final_df = final_df[mask_in]
    
    # Now we have the subset of households meeting all criteria.
    # We need to group by 'ent' (State) and calculate:
    # 1. Average of su03 (# Total plots/pieces of land)
    # 2. Count of households (size of group)
    
    # Group by 'ent'
    grouped = final_df.groupby('ent', as_index=False).agg(
        avg_plots=('su03', 'mean'),
        count_households=('folio', 'count')
    )
    
    # Filter for groups where average # Total plots/pieces of land > 0
    # Since su03 is float, mean will be float. If all are NaN or 0, mean is NaN or 0.
    # The condition is strictly greater than 0.
    valid_groups = grouped[grouped['avg_plots'] > 0]
    
    # Sort by avg_plots descending
    valid_groups = valid_groups.sort_values(by='avg_plots', ascending=False)
    
    # Select top 10
    top_10 = valid_groups.head(10)
    
    # Rename columns to match expected output format if necessary, but the question asks for:
    # "Which 10 values of 'State' ... have the highest average ... For each, also give that average, and the number"
    # So columns should be: ent, avg_plots, count_households
    
    # Ensure column names are clean
    top_10 = top_10.rename(columns={'ent': 'State', 'avg_plots': 'average_total_plots', 'count_households': 'number_of_households'})
    
    return top_10