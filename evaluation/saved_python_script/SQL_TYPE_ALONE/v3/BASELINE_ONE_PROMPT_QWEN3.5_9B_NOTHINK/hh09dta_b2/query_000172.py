import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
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
    
    # Merge portad and ah on folio and ls
    df_merged = df_portad.merge(df_ah, on=['folio', 'ls'], how='inner')
    
    # Filter for Distrito Federal (9) and owns living house (1)
    df_ref = df_merged[
        (df_merged['ent'] == 9) & 
        (df_merged['ah03a'] == 1)
    ].copy()
    
    # Calculate average value of living house for reference group
    # ah04a_2 is the value. Ignore NaNs.
    avg_value_df = df_ref['ah04a_2'].dropna().mean()
    
    # Filter for Oaxaca (20) and owns living house (1)
    df_target = df_merged[
        (df_merged['ent'] == 20) & 
        (df_merged['ah03a'] == 1)
    ].copy()
    
    # Filter where value > average
    df_result = df_target[
        (df_target['ah04a_2'] > avg_value_df) & 
        (~df_target['ah04a_2'].isna())
    ].copy()
    
    # Select and rename columns
    df_result = df_result[['folio', 'ent', 'ah04a_2']].copy()
    df_result.columns = ['Household ID', 'State', 'Value living house']
    
    # Map state code to name
    df_result['State'] = df_result['State'].map(state_map)
    
    return df_result