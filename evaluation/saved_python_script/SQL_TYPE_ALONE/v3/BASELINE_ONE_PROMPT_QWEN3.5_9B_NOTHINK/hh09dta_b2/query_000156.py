import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_in = tables["ii_in"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge tables on folio
    df_merged = df_portad.merge(df_vlh, on='folio', how='inner')
    df_merged = df_merged.merge(df_in, on='folio', how='inner')
    
    # Filter for "Unsafe" or "Very unsafe" (vlh04) and "Yes" for Liconsa Milk (in03a)
    # vlh04: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe
    # in03a: 1=Yes, 3=No, 8=DK
    mask = (df_merged['vlh04'].isin([3, 4])) & (df_merged['in03a'] == 1)
    df_filtered = df_merged[mask]
    
    # Group by state and count total households and matching households
    df_grouped = df_filtered.groupby('ent').agg(
        total_households=('folio', 'count'),
        matching_households=('folio', 'count')
    ).reset_index()
    
    # Rename ent to State
    df_grouped = df_grouped.rename(columns={'ent': 'State'})
    
    # Map state codes to names
    df_grouped['State'] = df_grouped['State'].map(state_map)
    
    # Filter for states with at least 100 matching households
    df_result = df_grouped[df_grouped['matching_households'] >= 100]
    
    # Sort by matching_households descending and take top 5
    df_result = df_result.sort_values('matching_households', ascending=False).head(5)
    
    # Select columns
    df_result = df_result[['State', 'total_households', 'matching_households']]
    
    return df_result