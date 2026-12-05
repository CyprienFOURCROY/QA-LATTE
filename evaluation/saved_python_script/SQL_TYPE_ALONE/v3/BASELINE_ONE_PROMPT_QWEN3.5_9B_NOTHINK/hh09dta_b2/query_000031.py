import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    
    # Map 'ent' to 'State'
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }
    
    df_portad['State'] = df_portad['ent'].map(state_map)
    
    # Merge portad with vlh on folio
    df_merged = df_portad.merge(df_vlh, on='folio', how='inner')
    
    # Select relevant columns
    df_filtered = df_merged[['State', 'edad', 'vlh18a']]
    
    # Drop rows where vlh18a is NaN
    df_filtered = df_filtered.dropna(subset=['vlh18a'])
    
    # Group by State and calculate aggregates
    result = df_filtered.groupby('State').agg(
        avg_rob_2005=('vlh18a', 'mean'),
        avg_age=('edad', 'mean'),
        num_households=('vlh18a', 'count')
    ).reset_index()
    
    # Filter where avg_rob_2005 > 0.05
    result = result[result['avg_rob_2005'] > 0.05]
    
    # Sort by avg_rob_2005 descending
    result = result.sort_values(by='avg_rob_2005', ascending=False)
    
    # Rename columns to match expected output format if necessary, but keeping descriptive names is usually fine.
    # The question asks for: average "Total times entered rob house/business/parcel since 2005", average "Age Interviewed", number of households.
    # Let's ensure column names are clear.
    result = result.rename(columns={
        'avg_rob_2005': 'average_Total_times_entered_rob_house_business_parcel_since_2005',
        'avg_age': 'average_Age_Interviewed',
        'num_households': 'number_of_households'
    })
    
    return result