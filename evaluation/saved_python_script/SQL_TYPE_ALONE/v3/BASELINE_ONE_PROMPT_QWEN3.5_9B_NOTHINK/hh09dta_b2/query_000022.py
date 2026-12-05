import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Map state code to name
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad and crh on folio
    df_merged = df_portad.merge(df_crh, on='folio', how='inner')
    
    # Filter for Oaxaca (ent == 20)
    df_oaxaca = df_merged[df_merged['ent'] == 20].copy()
    
    # Calculate average of crh04_2 for Oaxaca, ignoring NaN
    avg_debt = df_oaxaca['crh04_2'].dropna().mean()
    
    # Filter for lost total crop (se01e) being 1 (Yes) or 3 (No)
    # Note: The schema shows se01e is in ii_se, but the sample data provided for ii_se shows se01e values.
    # However, the sample data for ii_se in the prompt shows 'se01e': 3.0 for all rows.
    # We need to merge ii_se as well.
    
    df_se = tables["ii_se"]
    df_merged_se = df_merged.merge(df_se, on='folio', how='inner')
    
    # Filter for Oaxaca
    df_oaxaca_se = df_merged_se[df_merged_se['ent'] == 20].copy()
    
    # Filter for se01e in [1, 3]
    df_filtered = df_oaxaca_se[df_oaxaca_se['se01e'].isin([1.0, 3.0])]
    
    # Filter for debt > average
    df_final = df_filtered[df_filtered['crh04_2'] > avg_debt]
    
    # Select required columns
    result = df_final[['folio', 'crh04_2', 'se01e']].copy()
    result.columns = ['Household ID', 'Value pesos total debts + interests', 'Last 5 years HH: lost total crop']
    
    return result