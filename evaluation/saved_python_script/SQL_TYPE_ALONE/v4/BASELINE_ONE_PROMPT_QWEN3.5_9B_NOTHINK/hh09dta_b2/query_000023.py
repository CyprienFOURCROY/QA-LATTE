import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_vlh = tables["ii_vlh"]
    df_nna = tables["ii_nna"]

    # Map state codes to names
    state_map = {
        2: 'Baja California', 3: 'Baja California Sur', 4: 'Campeche', 5: 'Coahuila',
        6: 'Colima', 7: 'Chiapas', 9: 'Distrito Federal', 10: 'Durango', 11: 'Guanajuato',
        12: 'Guerrero', 13: 'Hidalgo', 14: 'Jalisco', 15: 'Estado de México', 16: 'Michoacán',
        17: 'Morelos', 18: 'Nayarit', 19: 'Nuevo León', 20: 'Oaxaca', 21: 'Puebla',
        22: 'Querétaro', 25: 'Sinaloa', 26: 'Sonora', 28: 'Tamaulipas', 29: 'Tlaxcala',
        30: 'Veracruz', 31: 'Yucatán', 32: 'Zacatecas'
    }

    # Merge all tables on 'folio'
    merged = df_portad.merge(df_vlh, on='folio', how='inner')
    merged = merged.merge(df_nna, on='folio', how='inner')

    # Calculate average of nna02 ignoring NaN
    avg_nna02 = merged['nna02'].mean()

    # Filter conditions:
    # 1. nna02 > avg_nna02
    # 2. vlh14a == 1 (Yes)
    # Note: vlh14a is float32, so 1.0 represents Yes
    filtered = merged[
        (merged['nna02'] > avg_nna02) &
        (merged['vlh14a'] == 1.0)
    ]

    # Map state codes to names and count
    filtered['state_name'] = filtered['ent'].map(state_map)

    counts = filtered.groupby('state_name').size().reset_index(name='count')

    # Sort by count descending
    counts = counts.sort_values('count', ascending=False)

    return counts