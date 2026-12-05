import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad (state) with inr (meat sales)
    df_merged = df_portad.merge(df_inr, on='folio', how='left')
    
    # Map 'ent' to state name
    df_merged['state_name'] = df_merged['ent'].map(state_map)
    
    # Get meat sales column
    meat_col = 'inr03c'
    
    # Replace NaN with 0 as per instructions
    df_merged['meat_sales'] = df_merged[meat_col].fillna(0)
    
    # Group by state and calculate average
    result = df_merged.groupby('state_name')['meat_sales'].mean().reset_index()
    result.columns = ['State', 'average_meat_sales']
    
    return result