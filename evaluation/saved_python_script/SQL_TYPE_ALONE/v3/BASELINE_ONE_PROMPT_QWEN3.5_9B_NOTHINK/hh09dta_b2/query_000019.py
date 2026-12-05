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
    
    # Get the folios of these households
    folios_with_electronic = df_ah[mask_electronic]['folio'].unique()
    
    # Filter portad to get states for these households
    df_portad_filtered = df_portad[df_portad['folio'].isin(folios_with_electronic)]
    
    # Map state codes to names
    df_portad_filtered['state_name'] = df_portad_filtered['ent'].map(state_map)
    
    # Filter ah to get value electronic device for these households
    # Column 'ah04e_2' is the value, 'ah04e_1' indicates if value exists (1=Yes, 8=DK)
    # We treat missing values (NaN) and DK (8) as 0 for the average calculation as per instructions
    # However, the instruction says "missing values count as 0". 
    # In the sample data, 'ah04e_1' is 1.0 (Yes) for the first row, but 'ah04e_2' is 1500.0.
    # For rows where 'ah04e_1' is not 1, or 'ah04e_2' is NaN, we treat the value as 0.
    
    df_ah_filtered = df_ah[df_ah['folio'].isin(folios_with_electronic)].copy()
    
    # Create a column for the value, treating NaN and non-1 'ah04e_1' as 0
    # Actually, the instruction says "missing values count as 0". 
    # Let's assume if 'ah04e_2' is NaN, it's 0. If 'ah04e_1' is not 1, it might not be applicable, 
    # but the question asks for average of "Value electronic device" across households where "HHM owns electronic device?" is Yes.
    # So we only care about the value column 'ah04e_2'. If it's missing, count as 0.
    df_ah_filtered['value_electronic'] = df_ah_filtered['ah04e_2'].fillna(0)
    
    # Merge to get state names and values
    df_merged = df_portad_filtered.merge(df_ah_filtered[['folio', 'value_electronic']], on='folio', how='left')
    
    # Group by state name and calculate average
    avg_by_state = df_merged.groupby('state_name')['value_electronic'].mean().reset_index()
    avg_by_state.columns = ['State', 'average_value']
    
    # Sort by average_value descending and take top 10
    top_10 = avg_by_state.sort_values('average_value', ascending=False).head(10)
    
    return top_10