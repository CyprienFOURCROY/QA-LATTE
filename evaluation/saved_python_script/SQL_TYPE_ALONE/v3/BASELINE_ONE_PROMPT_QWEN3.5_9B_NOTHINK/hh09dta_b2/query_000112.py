import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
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
    
    # Merge portad and in tables on folio
    merged = df_portad.merge(df_in, on='folio', how='inner')
    
    # Filter for "Amount received directly Other Government Program" > 0
    # Column name is 'in02a10'
    mask = merged['in02a10'] > 0
    subset = merged[mask]
    
    # Calculate average age for this subset
    avg_age = subset['edad'].mean()
    
    # Filter for State == "Oaxaca" (code 20) and Age > avg_age
    oaxaca_mask = merged['ent'] == 20
    final_mask = oaxaca_mask & (merged['edad'] > avg_age)
    
    result = merged[final_mask][['folio', 'edad', 'ent']]
    
    # Map state code to name
    result['ent'] = result['ent'].map(state_map)
    
    # Rename columns to match request
    result = result.rename(columns={'folio': 'Household ID', 'edad': 'Age Interviewed', 'ent': 'State'})
    
    return result