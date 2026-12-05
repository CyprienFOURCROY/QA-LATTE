import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_su = tables["ii_su"]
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

    # Filter households where "Feel safe at home?" is "Unsafe" (3) or "Very unsafe" (4)
    # vlh04: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe
    unsafe_mask = (df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)
    df_vlh_unsafe = df_vlh[unsafe_mask].copy()

    # Merge with portad to get state info
    df_merged = df_vlh_unsafe.merge(df_portad[['folio', 'ent']], on='folio', how='inner')

    # Map state code to name
    df_merged['state_name'] = df_merged['ent'].map(state_map)

    # Filter out NaN states if any (though schema implies valid codes)
    df_merged = df_merged.dropna(subset=['state_name'])

    # Group by state and count households
    state_counts = df_merged.groupby('state_name').size().reset_index(name='household_count')

    # Sort by count descending and take top 5
    top_5_states = state_counts.nlargest(5, 'household_count')

    # For each of these top 5 states, calculate the max "Total times entered rob house/business/parcel"
    # This corresponds to vlh18. Ignore missing values.
    result_data = []
    for _, row in top_5_states.iterrows():
        state = row['state_name']
        count = row['household_count']
        
        # Filter vlh_unsafe for this state and get max vlh18
        state_df = df_vlh_unsafe[df_vlh_unsafe['folio'].isin(df_merged[df_merged['state_name'] == state]['folio'])]
        max_rob = state_df['vlh18'].max()
        
        result_data.append({
            'State': state,
            'household_count': count,
            'max_total_rob': max_rob
        })

    result_df = pd.DataFrame(result_data)
    
    # Ensure column order matches typical expectations or just return as is
    # The question asks for: State, number (count), max_total_rob
    return result_df[['State', 'household_count', 'max_total_rob']]