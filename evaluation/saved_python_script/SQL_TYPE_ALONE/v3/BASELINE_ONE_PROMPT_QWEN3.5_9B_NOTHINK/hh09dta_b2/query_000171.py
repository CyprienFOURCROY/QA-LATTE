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
    
    # Filter households where "HHM owns electronic device?" is Yes (1)
    # This corresponds to column 'ah03e' in ii_ah
    mask_electronic = df_ah['ah03e'] == 1.0
    
    # Filter portad for these households
    df_filtered = df_portad[mask_electronic]
    
    # Merge with state info (ent column)
    # We need to group by state and calculate average value of electronic device
    # Value electronic device is 'ah04e_2' in ii_ah
    
    # Create a dataframe with state and value
    df_state_value = df_ah[mask_electronic].copy()
    df_state_value['state_code'] = df_portad.loc[mask_electronic, 'ent']
    
    # Map state codes to names
    df_state_value['state_name'] = df_state_value['state_code'].map(state_map)
    
    # Calculate average value per state, ignoring NaN
    avg_values = df_state_value.groupby('state_name')['ah04e_2'].mean().reset_index()
    avg_values.columns = ['State', 'Average_Value']
    
    # Filter states where average > 10000
    avg_values = avg_values[avg_values['Average_Value'] > 10000]
    
    # Sort by average descending and take top 5
    top_5 = avg_values.sort_values('Average_Value', ascending=False).head(5)
    
    # Ensure we have exactly 5 rows if possible, or fewer if not enough states meet criteria
    # The question asks for "Which 5 values... have the highest", implying we return the top 5 found.
    
    return top_5