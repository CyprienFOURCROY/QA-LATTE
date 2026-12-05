import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_crh = tables["ii_crh"]
    
    # Filter households where "Last 12 months money owed credit/loans" is "Value"
    # In ii_crh, this corresponds to column 'crh02_1' having value 1.0
    # We merge on 'folio'
    merged = df_portad.merge(df_crh, on='folio', how='inner')
    
    # Filter for crh02_1 == 1.0 (Value)
    filtered = merged[merged['crh02_1'] == 1.0]
    
    # Map 'ent' to state names based on the provided metadata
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
    
    # Add state name column
    filtered['state_name'] = filtered['ent'].map(state_map)
    
    # Group by state_name and calculate average age and count
    grouped = filtered.groupby('state_name').agg(
        avg_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()
    
    # Filter states with at least 10 households
    filtered_states = grouped[grouped['count'] >= 10]
    
    # Sort by average age descending and take top 5
    top_5 = filtered_states.sort_values('avg_age', ascending=False).head(5)
    
    # Select and rename columns for output
    result = top_5[['state_name', 'avg_age', 'count']].copy()
    result.columns = ['State', 'average_age', 'num_households']
    
    return result