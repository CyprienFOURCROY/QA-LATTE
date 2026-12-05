import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
    
    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    # Merge portad and su on folio
    df_merged = df_portad.merge(df_su, on='folio', how='inner')
    
    # Filter: su01 == 1 (Yes) and se01d == 1 (Yes)
    # Note: se01d is in ii_se, so we need to merge with ii_se as well
    df_se = tables["ii_se"]
    df_merged = df_merged.merge(df_se, on='folio', how='inner')
    
    # Apply filters
    # su01: 1 = Yes
    # se01d: 1 = Yes
    filtered_df = df_merged[
        (df_merged['su01'] == 1) & 
        (df_merged['se01d'] == 1)
    ].copy()
    
    if filtered_df.empty:
        return pd.DataFrame(columns=['State', 'average_age', 'count'])
    
    # Map state codes to names
    filtered_df['State_Name'] = filtered_df['ent'].map(state_map)
    
    # Group by State_Name and calculate average age and count
    grouped = filtered_df.groupby('State_Name').agg(
        average_age=('edad', 'mean'),
        count=('folio', 'count')
    ).reset_index()
    
    # Calculate overall average age
    overall_avg_age = grouped['average_age'].mean()
    
    # Filter groups where average_age > overall_avg_age
    result = grouped[grouped['average_age'] > overall_avg_age].copy()
    
    # Sort by average_age descending
    result = result.sort_values('average_age', ascending=False)
    
    # Select and rename columns
    result = result[['State_Name', 'average_age', 'count']].rename(columns={'State_Name': 'State'})
    
    return result