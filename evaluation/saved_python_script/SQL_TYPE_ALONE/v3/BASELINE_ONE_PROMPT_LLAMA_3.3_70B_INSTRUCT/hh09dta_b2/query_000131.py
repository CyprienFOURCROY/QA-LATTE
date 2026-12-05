import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_ah = tables["ii_ah"]
    df_portad = tables["ii_portad"]

    # Filter households with "Value electronic device?" as "Yes" and "Value electronic device" greater than 0
    df_ah_filtered = df_ah[(df_ah['ah04e_1'] == 1) & (df_ah['ah04e_2'] > 0)]

    # Merge with ii_portad to get "State"
    df_merged = pd.merge(df_ah_filtered, df_portad, on='folio')

    # Group by "State" and calculate average "Value electronic device" and count of households
    df_grouped = df_merged.groupby('ent')['ah04e_2'].agg(['mean', 'count']).reset_index()

    # Filter groups with at least 3 households and average "Value electronic device" greater than 1000
    df_filtered = df_grouped[(df_grouped['count'] >= 3) & (df_grouped['mean'] > 1000)]

    # Sort by average "Value electronic device" in descending order and select top 10
    df_sorted = df_filtered.sort_values(by='mean', ascending=False).head(10)

    # Map "State" codes to names
    state_map = {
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
    df_sorted['ent'] = df_sorted['ent'].map(state_map)

    # Rename columns
    df_sorted = df_sorted.rename(columns={'ent': 'State', 'mean': 'Average Value', 'count': 'Number of Households'})

    return df_sorted