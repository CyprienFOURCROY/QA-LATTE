import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad and ah on folio
    merged = df_portad.merge(df_ah, on='folio', how='left')
    
    # Extract state name
    merged['State'] = merged['ent'].map(state_map)
    
    # Calculate total value of electronic device per household
    # ah04e_2 is the value, ah04e_1 indicates if they own it (1=Yes, 3=No, 8=DK)
    # We only sum if they own it (1) and replace NaN with 0
    merged['elec_value'] = merged.apply(lambda row: row['ah04e_2'] if row['ah04e_1'] == 1 else 0.0, axis=1)
    
    # Group by State and calculate mean
    result = merged.groupby('State')['elec_value'].mean().reset_index()
    result.columns = ['State', 'average_electronic_device_value']
    
    # Sort by average descending
    result = result.sort_values(by='average_electronic_device_value', ascending=False)
    
    return result