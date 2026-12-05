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
    
    # Filter households where "Do you know family/friend who has been robbed house/business in the last 5 years?" is "Yes"
    # This corresponds to column 'vlh08a' in ii_vlh
    # Values: 1: Yes, 3: No
    mask_robbed_5y = df_vlh['vlh08a'] == 1.0
    
    # Filter households for which the average "Age Interviewed" of these households is greater than 40
    # We need to group by state (ent) and calculate average age (edad)
    # Then filter groups where avg_age > 40
    
    # First, let's get the unique states and their average ages for the filtered households
    df_filtered = df_portad[mask_robbed_5y]
    
    if len(df_filtered) == 0:
        return pd.DataFrame({"state": [], "household_count": [], "avg_age": []})
    
    # Group by state and calculate average age
    agg_df = df_filtered.groupby('ent').agg({
        'edad': 'mean',
        'folio': 'count'
    }).reset_index()
    
    # Rename columns
    agg_df.columns = ['state_code', 'avg_age', 'household_count']
    
    # Filter for average age > 40
    agg_df = agg_df[agg_df['avg_age'] > 40]
    
    # Sort by household_count descending, then by avg_age descending (to handle ties consistently if needed, though not specified)
    # The question asks for the 5 values with the highest number of households
    agg_df = agg_df.sort_values(by=['household_count', 'avg_age'], ascending=[False, False])
    
    # Take top 5
    top_5 = agg_df.head(5)
    
    # Map state codes to names
    top_5['state'] = top_5['state_code'].map(state_map)
    
    # Select and order columns
    result = top_5[['state', 'household_count', 'avg_age']]
    
    return result