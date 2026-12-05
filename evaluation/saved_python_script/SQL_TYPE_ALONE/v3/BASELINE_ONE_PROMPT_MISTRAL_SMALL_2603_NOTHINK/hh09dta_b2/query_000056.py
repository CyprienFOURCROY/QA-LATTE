import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]
    df_ah = tables["ii_ah"]

    # Merge ii_ah with ii_portad on folio and ls
    merged_ah_portad = pd.merge(df_ah, df_portad, on=['folio', 'ls'], how='inner')

    # Filter households where "Value electronic device?" is "Yes" (ah04e_1 == 1)
    electronic_device_yes = merged_ah_portad[merged_ah_portad['ah04e_1'] == 1]

    # Group by 'ent' (state) and calculate average 'ah04e_2' (Value electronic device) and count
    grouped = electronic_device_yes.groupby('ent').agg(
        avg_value=('ah04e_2', 'mean'),
        count=('ah04e_2', 'size')
    ).reset_index()

    # Filter states with at least 10 households
    filtered = grouped[grouped['count'] >= 10]

    # Sort by average value descending and take top 5
    top5 = filtered.sort_values('avg_value', ascending=False).head(5)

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

    top5['state_name'] = top5['ent'].map(state_mapping)

    # Select and rename columns for output
    result = top5[['state_name', 'avg_value', 'count']].rename(
        columns={'state_name': 'State', 'avg_value': 'Average Value', 'count': 'Number of Households'}
    )

    return result