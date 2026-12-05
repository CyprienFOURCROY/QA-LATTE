import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map state code to name
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Filter for Jalisco and Age > 30
    df_filtered = df_portad[df_portad['ent'] == 14 & (df_portad['edad'] > 30)]
    
    # Merge with vlh to get the robbery metric
    df_merged = df_filtered.merge(df_vlh, on='folio')
    
    # Calculate average robbery times (ignoring NaN)
    avg_robbery = df_merged['vlh18a'].mean()
    
    # Filter for households where robbery times > average
    df_final = df_merged[df_merged['vlh18a'] > avg_robbery]
    
    # Calculate the required averages
    avg_age = df_final['edad'].mean()
    avg_other_gov = df_final['in01a10_1'].mean()
    
    return pd.DataFrame({
        "average_age": [avg_age],
        "average_other_gov": [avg_other_gov]
    })