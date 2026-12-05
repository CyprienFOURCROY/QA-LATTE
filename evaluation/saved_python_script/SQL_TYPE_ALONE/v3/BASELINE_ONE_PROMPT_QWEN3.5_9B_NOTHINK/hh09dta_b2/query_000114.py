import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Map 'ent' to 'State'
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    df_portad['State'] = df_portad['ent'].map(state_map)
    
    # Merge to get State for each row in ii_in
    df_merged = df_in.merge(df_portad[['folio', 'ent', 'State']], on='folio', how='left')
    
    # Identify the column for "Amount received directly Other Government Program"
    # Based on schema: in02a10
    target_col = 'in02a10'
    
    # Filter households where amount > 0
    # Note: The column might contain NaN or 0. We filter for > 0.
    # Also need to handle potential non-numeric values if any, but schema says float32.
    mask = df_merged[target_col] > 0
    df_filtered = df_merged[mask]
    
    if df_filtered.empty:
        return pd.DataFrame({"State": [], "average_amount": []})
    
    # Group by State and calculate average
    result = df_filtered.groupby('State')[target_col].mean().reset_index()
    result.columns = ['State', 'average_amount']
    
    # Sort by average_amount descending and take top 5
    result = result.sort_values('average_amount', ascending=False).head(5)
    
    return result