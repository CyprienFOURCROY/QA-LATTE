import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_nna = tables["ii_nna"]
    df_ah = tables["ii_ah"]
    df_se = tables["ii_se"]

    # Filter households where "Saved" is 9 (se05_1i == 10) and "Value other house" > 0 (ah04b_2 > 0)
    saved_households = df_se[df_se['se05_1i'] == 10]
    value_other_house_positive = df_ah[df_ah['ah04b_2'] > 0]

    # Merge the filtered dataframes
    merged = pd.merge(saved_households, value_other_house_positive, on='folio', how='inner')

    # Calculate the required metrics
    merged['nna02'] = merged['nna02'].fillna(0)
    grouped = merged.groupby('ent').agg(
        total_nna02=('nna02', 'sum'),
        avg_ah04b_2=('ah04b_2', 'mean'),
        count=('folio', 'size')
    ).reset_index()

    # Filter groups with more than 5 households and average value > 50000
    filtered = grouped[(grouped['count'] > 5) & (grouped['avg_ah04b_2'] > 50000)]

    # Sort by total_nna02 descending
    result = filtered.sort_values('total_nna02', ascending=False)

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

    result['State'] = result['ent'].map(state_mapping)
    result = result[['State', 'total_nna02', 'avg_ah04b_2', 'count']]

    return result