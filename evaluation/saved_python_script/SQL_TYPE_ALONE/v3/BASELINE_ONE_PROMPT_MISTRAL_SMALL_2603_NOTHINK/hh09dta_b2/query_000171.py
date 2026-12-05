import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_ent_map = {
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

    # Filter households where HHM owns electronic device (ah03e == 1)
    electronic_owners = df_ah[df_ah['ah03e'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(electronic_owners, df_portad, on='folio')

    # Filter for rows where ah04e_2 (Value electronic device) is not NaN
    valid_values = merged[merged['ah04e_2'].notna()]

    # Map ent to state name
    valid_values['state_name'] = valid_values['ent'].map(df_ent_map)

    # Group by state and calculate average value
    state_avg = valid_values.groupby('state_name')['ah04e_2'].mean().reset_index()

    # Filter states with average > 10000
    filtered_states = state_avg[state_avg['ah04e_2'] > 10000]

    # Sort by average value descending and take top 5
    top_states = filtered_states.sort_values('ah04e_2', ascending=False).head(5)

    # Rename columns for output
    result = top_states.rename(columns={'state_name': 'state', 'ah04e_2': 'average_value'})

    return result