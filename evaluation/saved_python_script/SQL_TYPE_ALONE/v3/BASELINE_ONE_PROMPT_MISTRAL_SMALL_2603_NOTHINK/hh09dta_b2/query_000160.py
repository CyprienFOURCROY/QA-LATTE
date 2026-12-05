import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_vlh = tables["ii_vlh"]

    # Merge tables on 'folio' and 'ls'
    merged = pd.merge(df_portad, df_ah, on=['folio', 'ls'], how='inner')
    merged = pd.merge(merged, df_vlh, on=['folio', 'ls'], how='inner')

    # Filter for households where "Feel safe at home?" is "Very safe" or "Safe"
    safe_mask = (merged['vlh04'] == 1) | (merged['vlh04'] == 2)
    safe_df = merged[safe_mask]

    # Calculate average "Value electronic device" (ah04e_2) by state (ent)
    avg_by_state = safe_df.groupby('ent')['ah04e_2'].mean().reset_index()

    # Sort by average value descending and take top 10
    top_10 = avg_by_state.sort_values('ah04e_2', ascending=False).head(10)

    # Map state codes to names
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

    top_10['state_name'] = top_10['ent'].map(state_mapping)

    # Select and rename columns for final output
    result = top_10[['state_name', 'ah04e_2']].rename(columns={'state_name': 'state', 'ah04e_2': 'average_value'})

    return result