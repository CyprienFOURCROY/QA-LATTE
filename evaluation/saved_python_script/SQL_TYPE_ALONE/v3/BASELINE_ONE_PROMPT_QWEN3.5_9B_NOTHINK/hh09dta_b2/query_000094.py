import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    
    # Filter households where nna01 is 1 (Yes)
    # Join on 'folio'
    merged = df_portad.merge(df_nna, on='folio', how='inner')
    
    # Filter for nna01 == 1
    filtered = merged[merged['nna01'] == 1.0]
    
    # Map 'ent' to state names to get readable names for the top 5
    state_map = {
        2: 'Baja California',
        3: 'Baja California Sur',
        4: 'Campeche',
        5: 'Coahuila',
        6: 'Colima',
        7: 'Chiapas',
        9: 'Distrito Federal',
        10: 'Durango',
        11: 'Guanajuato',
        12: 'Guerrero',
        13: 'Hidalgo',
        14: 'Jalisco',
        15: 'Estado de México',
        16: 'Michoacán',
        17: 'Morelos',
        18: 'Nayarit',
        19: 'Nuevo León',
        20: 'Oaxaca',
        21: 'Puebla',
        22: 'Querétaro',
        25: 'Sinaloa',
        26: 'Sonora',
        28: 'Tamaulipas',
        29: 'Tlaxcala',
        30: 'Veracruz',
        31: 'Yucatán',
        32: 'Zacatecas'
    }
    
    # Calculate average age per state
    avg_age_by_state = filtered.groupby('ent')['edad'].mean().reset_index()
    avg_age_by_state.columns = ['state_code', 'avg_age']
    
    # Map codes to names
    avg_age_by_state['state_name'] = avg_age_by_state['state_code'].map(state_map)
    
    # Sort by average age descending and take top 5
    top_5 = avg_age_by_state.nlargest(5, 'avg_age')
    
    # Select columns and rename for output
    result = top_5[['state_name', 'avg_age']].copy()
    result.columns = ['State', 'Average Age']
    
    return result