import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_su = tables["ii_su"]
    
    # Filter households where HHM uses a plot/land for showing/farming/vegetable and owns an electronic device
    filtered_portad = df_portad[df_portad['rel'] == 20.0]
    filtered_ah = df_ah[df_ah['ah03e'] == 1.0]
    filtered_su = df_su[df_su['su01'] == 1.0]
    
    # Merge the filtered DataFrames on 'folio'
    merged_df = pd.merge(filtered_portad, filtered_ah, on='folio')
    merged_df = pd.merge(merged_df, filtered_su, on='folio')
    
    # Replace NaN values in 'ah04e_2' with 0
    merged_df['ah04e_2'].fillna(0, inplace=True)
    
    # Group by 'su021' (Parcels/Owned Land) and calculate required statistics
    result = merged_df.groupby('su021').agg({
        'ah04e_2': 'mean',
        'su03': 'mean',
        'folio': 'count'
    }).reset_index()
    
    # Rename columns for clarity
    result.columns = ['parcels_owned_land', 'avg_value_electronic_device', 'avg_total_plots', 'num_households']
    
    # Sort by 'avg_value_electronic_device' in descending order and select top 5
    result = result.sort_values(by='avg_value_electronic_device', ascending=False).head(5)
    
    return result