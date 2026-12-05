import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_se = tables["ii_se"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California", 3: "Baja California Sur", 4: "Campeche", 5: "Coahuila",
        6: "Colima", 7: "Chiapas", 9: "Distrito Federal", 10: "Durango", 11: "Guanajuato",
        12: "Guerrero", 13: "Hidalgo", 14: "Jalisco", 15: "Estado de México", 16: "Michoacán",
        17: "Morelos", 18: "Nayarit", 19: "Nuevo León", 20: "Oaxaca", 21: "Puebla",
        22: "Querétaro", 25: "Sinaloa", 26: "Sonora", 28: "Tamaulipas", 29: "Tlaxcala",
        30: "Veracruz", 31: "Yucatán", 32: "Zacatecas"
    }
    
    # Filter households where "Borrowed helped HH events" (se05_1a) is "Borrowed" (1)
    # Note: The sample shows se05_1a as nan for the provided rows, but the metadata says 1: Borrowed.
    # We assume the data contains 1 for "Borrowed".
    mask_borrowed = df_se['se05_1a'] == 1.0
    df_borrowed = df_se[mask_borrowed]
    
    # Compute average age for these households
    avg_age_borrowed = df_portad[df_portad['folio'].isin(df_borrowed['folio'])]['edad'].mean()
    
    # Filter households whose age is greater than this average
    df_target = df_portad[df_portad['edad'] > avg_age_borrowed]
    
    # Count states and sort
    state_counts = df_target.groupby('ent').size().reset_index(name='count')
    state_counts = state_counts.sort_values('count', ascending=False)
    
    # Map state codes to names and select top 5
    state_counts['State'] = state_counts['ent'].map(state_map)
    result = state_counts.head(5)[['State', 'count']]
    
    return result