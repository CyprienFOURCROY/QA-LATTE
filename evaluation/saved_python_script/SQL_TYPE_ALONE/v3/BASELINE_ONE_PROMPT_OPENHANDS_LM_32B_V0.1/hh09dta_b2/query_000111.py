import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    
    # Filter households where "Last 5 years HH: disease/accident/hospital HHM?" is "Yes"
    df_se = tables["ii_se"]
    filtered_households = df_se[df_se['se01b'] == 1]['folio'].unique()
    
    # Filter the portad table for these households
    filtered_portad = df_portad[df_portad['folio'].isin(filtered_households)]
    
    # Merge with the in table to get the amounts
    merged_df = filtered_portad.merge(df_in, on='folio')
    
    # Group by state and calculate the mean of "Amount received directly Other Government Program"
    result = merged_df.groupby('ent')['in02a10'].mean().reset_index()
    
    # Filter out states where the mean is less than or equal to 1000
    result = result[result['in02a10'] > 1000]
    
    # Map state codes to their names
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
    
    result['state_name'] = result['ent'].map(state_mapping)
    
    # Select relevant columns
    result = result[['state_name', 'in02a10']]
    
    return result