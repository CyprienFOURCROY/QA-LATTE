import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_crh = tables["ii_crh"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Filter households where debt status is "Value" (code 1)
    # Note: The sample shows 'crh02_1' as 1.0 for "Value". We assume 1.0 is the target.
    # Also filter for "Unsafe" (3) or "Very unsafe" (1) for safety feeling.
    # Note: The sample shows 'vlh04' as 3.0 for "Unsafe". We assume 1="Very safe", 2="Safe", 3="Unsafe", 4="Very unsafe".
    # So we need vlh04 in [3, 4].
    
    # Merge portad and vlh on folio
    df_merged = df_portad.merge(df_vlh, on='folio', how='inner')
    
    # Merge with crh on folio
    df_final = df_merged.merge(df_crh, on='folio', how='inner')
    
    # Filter conditions
    # 1. Last 12 months money owed credit/loans is "Value" -> crh02_1 == 1.0
    # 2. Feel safe at home? is "Unsafe" (3) or "Very unsafe" (4) -> vlh04 in [3, 4]
    mask = (df_final['crh02_1'] == 1.0) & (df_final['vlh04'].isin([3, 4]))
    df_filtered = df_final[mask]
    
    if df_filtered.empty:
        return pd.DataFrame({"state_name": [], "avg_age": [], "count": []})
    
    # Group by state (ent) and age (edad)
    # We need to calculate average age per state for the filtered households
    # Then filter states where avg_age > 45
    # Then sort by avg_age descending and take top 5
    
    # Group by state code
    group_stats = df_filtered.groupby('ent').agg({
        'edad': 'mean',
        'folio': 'count'
    }).reset_index()
    
    # Rename columns
    group_stats.columns = ['state_code', 'avg_age', 'count']
    
    # Filter for avg_age > 45
    group_stats = group_stats[group_stats['avg_age'] > 45]
    
    # Sort by avg_age descending
    group_stats = group_stats.sort_values('avg_age', ascending=False)
    
    # Take top 5
    top_5 = group_stats.head(5)
    
    # Map state codes to names
    top_5['state_name'] = top_5['state_code'].map(state_map)
    
    # Select and order columns
    result = top_5[['state_name', 'avg_age', 'count']]
    
    return result