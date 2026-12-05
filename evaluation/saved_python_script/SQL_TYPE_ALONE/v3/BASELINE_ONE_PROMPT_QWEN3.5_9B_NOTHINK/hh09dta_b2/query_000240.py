import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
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

    # Filter households where "Feel safe at home?" is "Unsafe" or "Very unsafe"
    # vlh04: 1=Very safe, 2=Safe, 3=Unsafe, 4=Very unsafe
    unsafe_mask = (df_vlh['vlh04'] == 3) | (df_vlh['vlh04'] == 4)
    df_vlh_filtered = df_vlh[unsafe_mask].copy()

    # Filter households where "HHM owns electronic device?" is "Yes"
    # ah03e: 1=Yes, 3=No
    device_mask = df_ah['ah03e'] == 1
    df_ah_filtered = df_ah[device_mask].copy()

    # Merge the two filtered datasets on folio
    df_merged = df_vlh_filtered.merge(df_ah_filtered, on='folio', how='inner')

    # Map state codes to names
    df_merged['state_name'] = df_merged['ent'].map(state_map)

    # Filter for households that have a valid state name (in case of missing ent)
    df_final = df_merged[df_merged['state_name'].notna()]

    # Calculate average "Number of times robbed in HH" (vlh13) per state
    # Ignoring missing values
    avg_robbery = df_final.groupby('state_name')['vlh13'].mean()

    # Sort by average robbery count descending and take top 3
    top_3 = avg_robbery.sort_values(ascending=False).head(3)

    # Prepare result DataFrame
    result_data = []
    for state, avg in top_3.items():
        result_data.append({
            "State": state,
            "average_robbery": avg
        })

    return pd.DataFrame(result_data)