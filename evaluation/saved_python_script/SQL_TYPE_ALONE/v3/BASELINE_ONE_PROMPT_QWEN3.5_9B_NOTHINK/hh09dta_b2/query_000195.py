import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    df_ah = tables["ii_ah"]
    
    # Map state code to name
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Calculate average age
    avg_age = df_portad['edad'].mean()
    
    # Filter portad for Oaxaca (20)
    df_oaxaca = df_portad[df_portad['ent'] == 20]
    
    # Merge with se to check disaster
    df_merged = df_oaxaca.merge(df_se, on='folio', how='inner')
    
    # Filter for disaster = Yes (1)
    # Note: se01d is 'Last 5 years HH: lost viv/neg natural disaster'
    df_disaster = df_merged[df_merged['se01d'] == 1.0]
    
    # Filter for age > average age
    df_age = df_disaster[df_disaster['edad'] > avg_age]
    
    # Merge with ah to check motor vehicle
    df_final = df_age.merge(df_ah, on=['folio', 'ls'], how='inner')
    
    # Filter for motor vehicle = Yes (1)
    # Note: ah03d is 'HHM owns motor vehicle?'
    df_result = df_final[df_final['ah03d'] == 1.0]
    
    # Count households (unique folios)
    count = df_result['folio'].nunique()
    
    return pd.DataFrame({"count": [count]})