import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_inr = tables["ii_inr"]
    df_vlh = tables["ii_vlh"]

    # Filter households that produce/sell dairy food (inr02a == 1)
    dairy_producers = df_inr[df_inr['inr02a'] == 1.0]

    # Merge with portad to get state information
    merged = pd.merge(dairy_producers, df_portad, on='folio')

    # Merge with vlh to get robbery information
    merged = pd.merge(merged, df_vlh, on='folio')

    # Calculate total times entered rob house/business/parcel since 2005 (vlh18a)
    # Group by state and calculate average, count
    result = merged.groupby('ent').agg(
        avg_robbery_since_2005=('vlh18a', 'mean'),
        count=('vlh18a', 'count')
    ).reset_index()

    # Filter states with at least 15 households
    result = result[result['count'] >= 15]

    # Sort by average robbery descending and take top 5
    result = result.sort_values('avg_robbery_since_2005', ascending=False).head(5)

    # Rename columns for output
    result = result.rename(columns={
        'ent': 'state',
        'avg_robbery_since_2005': 'average_total_times_entered_rob_since_2005',
        'count': 'number_of_households'
    })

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

    result['state'] = result['state'].map(state_mapping)

    return result[['state', 'average_total_times_entered_rob_since_2005', 'number_of_households']]