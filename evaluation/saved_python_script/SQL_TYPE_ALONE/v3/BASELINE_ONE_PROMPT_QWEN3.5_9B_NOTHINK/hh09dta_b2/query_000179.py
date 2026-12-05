import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Map state codes to names
    state_map = {
        2: "Baja California",
        3: "Baja California Sur",
        4: "Campeche",
        5: "Coahuila",
        6: "Colima",
        7: "Chiapas",
        9: "Distrito Federal",
        10: "Durango",
        11: "Guanajuato",
        12: "Guerrero",
        13: "Hidalgo",
        14: "Jalisco",
        15: "Estado de México",
        16: "Michoacán",
        17: "Morelos",
        18: "Nayarit",
        19: "Nuevo León",
        20: "Oaxaca",
        21: "Puebla",
        22: "Querétaro",
        25: "Sinaloa",
        26: "Sonora",
        28: "Tamaulipas",
        29: "Tlaxcala",
        30: "Veracruz",
        31: "Yucatán",
        32: "Zacatecas"
    }
    
    # Group by state and find the maximum age for each
    max_age_by_state = df_portad.groupby('ent')['edad'].max().reset_index()
    max_age_by_state.columns = ['state_code', 'max_age']
    
    # Map state codes to names
    max_age_by_state['state_name'] = max_age_by_state['state_code'].map(state_map)
    
    # Sort by max_age descending and take top 5
    top_5 = max_age_by_state.nlargest(5, 'max_age')
    
    # Select columns and rename for output
    result = top_5[['state_name', 'max_age']].copy()
    result.columns = ['State', 'Maximum Age']
    
    return result