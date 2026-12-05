import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad and vlh on folio
    merged = df_portad.merge(df_vlh, on='folio', how='inner')
    
    # Filter households where "Number of times robbed in HH" (vlh13) > 0
    # Note: vlh13 is float32, might contain NaNs. We filter for > 0.
    filtered = merged[merged['vlh13'] > 0].copy()
    
    if filtered.empty:
        return pd.DataFrame({"state": [], "avg_robberies": []})
    
    # Group by state code and calculate average of vlh13
    grouped = filtered.groupby('ent')['vlh13'].mean().reset_index()
    grouped.columns = ['state_code', 'avg_robberies']
    
    # Sort by average robberies descending and take top 3
    top3 = grouped.nlargest(3, 'avg_robberies')
    
    # Map state codes to names
    top3['state'] = top3['state_code'].map(state_map)
    
    # Select and order columns
    result = top3[['state', 'avg_robberies']].copy()
    
    return result