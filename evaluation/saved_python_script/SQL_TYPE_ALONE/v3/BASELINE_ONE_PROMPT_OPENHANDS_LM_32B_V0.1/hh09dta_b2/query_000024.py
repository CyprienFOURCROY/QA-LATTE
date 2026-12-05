import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Merge the tables on 'folio' to get the state information along with robbery data
    merged_df = pd.merge(df_portad, df_vlh, on='folio')
    
    # Calculate the average of 'vlh18a' (Total times entered rob house/business/parcel since 2005) per state
    # Group by 'ent' (state) and calculate mean of 'vlh18a'
    avg_robbery_per_state = merged_df.groupby('ent')['vlh18a'].mean().reset_index()
    
    # Sort the results in descending order based on the average robbery count
    avg_robbery_per_state_sorted = avg_robbery_per_state.sort_values(by='vlh18a', ascending=False)
    
    # Get the top 5 states with the highest average robbery count
    top_5_states = avg_robbery_per_state_sorted.head(5)
    
    # Map the state codes to their names for better readability
    state_mapping = {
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
    
    # Apply the mapping to convert state codes to names
    top_5_states['state_name'] = top_5_states['ent'].map(state_mapping)
    
    # Select the relevant columns for the final output
    result = top_5_states[['state_name', 'vlh18a']]
    
    return result