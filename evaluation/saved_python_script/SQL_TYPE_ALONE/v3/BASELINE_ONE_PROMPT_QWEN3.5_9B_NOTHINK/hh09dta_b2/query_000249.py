import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map 'ent' (State) to a readable name for the final output, though the question asks for the values.
    # The question asks for "Which 5 values of 'State'". The column 'ent' contains the numeric codes.
    # We will return the numeric codes as they are the "values" in the dataset.
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila", 6: "Colima",
        7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato", 12: "Guerrero",
        13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán", 17: "Morelos",
        18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla", 22: "Querétaro",
        25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala", 30: "Veracruz",
        31: "Yucatán", 32: "Zacatecas"
    }
    
    # Merge portad and vlh on 'folio'
    df_merged = df_portad.merge(df_vlh, on='folio', how='inner')
    
    # Filter for "Very safe" (1) or "Safe" (2) based on 'vlh04'
    # Note: The sample shows vlh04 values like 2.0, 1.0. The metadata says:
    # 1: Very safe, 2: Safe, 3: Unsafe, 4: Very unsafe.
    mask_safe = (df_merged['vlh04'] == 1.0) | (df_merged['vlh04'] == 2.0)
    df_filtered = df_merged[mask_safe].copy()
    
    # Select the target column for robbery count since 2005
    # Column name: 'vlh18a' -> "Total times entered rob house/business/parcel since 2005"
    # Missing values count as 0.
    df_filtered['vlh18a'] = df_filtered['vlh18a'].fillna(0)
    
    # Group by State ('ent') and calculate the mean of 'vlh18a'
    group_stats = df_filtered.groupby('ent')['vlh18a'].mean().reset_index()
    group_stats.columns = ['ent', 'avg_robbery_count']
    
    # Sort by average robbery count descending and take top 5
    top_5 = group_stats.sort_values(by='avg_robbery_count', ascending=False).head(5)
    
    # Prepare the result dataframe
    # The question asks for "Which 5 values of 'State'". We return the 'ent' column.
    result = top_5[['ent', 'avg_robbery_count']].copy()
    result.columns = ['State', 'Average_Total_times_entered_rob_since_2005']
    
    return result