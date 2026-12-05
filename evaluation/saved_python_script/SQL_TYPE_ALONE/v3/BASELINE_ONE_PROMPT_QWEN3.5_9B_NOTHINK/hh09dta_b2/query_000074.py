import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    
    # Filter households where Age Interviewed (edad) is greater than 0
    # Note: The question asks for "households" but the data is at the individual level (ls).
    # However, since we are looking for the maximum age within the dataset for specific states,
    # and the state (ent) is constant per household (folio), filtering individuals with edad > 0
    # effectively gives us the set of ages for those households.
    # We then group by State (ent) and find the max age.
    
    filtered_df = df_portad[df_portad['edad'] > 0]
    
    # Group by State (ent) and find the maximum age (edad)
    max_age_by_state = filtered_df.groupby('ent')['edad'].max().reset_index()
    max_age_by_state.columns = ['ent', 'max_age']
    
    # Sort by max_age descending and take the top 5
    top_5 = max_age_by_state.nlargest(5, 'max_age')
    
    # Map the 'ent' code to the state name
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
    
    top_5['State'] = top_5['ent'].map(state_map)
    
    # Select and order columns: State, max_age
    result = top_5[['State', 'max_age']].reset_index(drop=True)
    
    return result