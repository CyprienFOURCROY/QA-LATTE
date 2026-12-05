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
    
    # Merge portad and ah on folio
    merged = df_portad.merge(df_ah, on='folio', how='inner')
    
    # Filter where "Value electronic device?" (ah03e) is Yes (1)
    # Note: The question asks for households where the answer is "Yes".
    # In the sample, ah03e is 1.0 for Yes.
    filtered = merged[merged['ah03e'] == 1.0]
    
    # Group by State (ent) and calculate average of ah04e_2 (Value electronic device)
    # Ignore missing values (NaN) automatically handled by mean()
    grouped = filtered.groupby('ent')['ah04e_2'].agg(['mean', 'count']).reset_index()
    
    # Filter groups with at least 10 households
    filtered_groups = grouped[grouped['count'] >= 10]
    
    # Sort by mean descending
    sorted_groups = filtered_groups.sort_values('mean', ascending=False)
    
    # Select top 5
    top5 = sorted_groups.head(5)
    
    # Map state codes to names
    top5['State'] = top5['ent'].map(state_map)
    
    # Select required columns and rename
    result = top5[['State', 'mean', 'count']].copy()
    result.columns = ['State', 'average_Value electronic device', 'number_of_households']
    
    return result