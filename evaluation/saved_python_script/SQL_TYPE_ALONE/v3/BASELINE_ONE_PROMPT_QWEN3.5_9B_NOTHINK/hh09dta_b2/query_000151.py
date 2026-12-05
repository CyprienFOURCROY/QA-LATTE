import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad and vlh on folio
    merged = df_portad.merge(df_vlh, on='folio', how='inner')
    
    # Map ent to state name
    merged['state_name'] = merged['ent'].map(state_map)
    
    # Select the target column and drop rows with NaN in it
    target_col = 'vlh18a'
    filtered = merged.dropna(subset=[target_col])
    
    # Group by state_name
    grouped = filtered.groupby('state_name').agg(
        num_households=('folio', 'count'),
        avg_rob=('vlh18a', 'mean')
    ).reset_index()
    
    # Filter groups with at least 5 households
    result = grouped[grouped['num_households'] >= 5]
    
    # Sort by average robbery count descending
    result = result.sort_values(by='avg_rob', ascending=False)
    
    # Select and rename columns for output
    result = result[['state_name', 'num_households', 'avg_rob']].rename(columns={
        'state_name': 'State',
        'num_households': 'number_of_households',
        'avg_rob': 'average_total_times_entered_rob_since_2005'
    })
    
    return result