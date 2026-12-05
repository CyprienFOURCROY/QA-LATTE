import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_in = tables["ii_in"]

    # Filter households with "Amount received directly Other Government Program" greater than 0
    df_in_filtered = df_in[df_in['in02a10'] > 0]

    # Merge df_portad with df_in_filtered on 'folio'
    df_merged = pd.merge(df_portad, df_in_filtered[['folio']], on='folio')

    # Compute average "Age Interviewed" for households with "Amount received directly Other Government Program" greater than 0
    avg_age = df_merged['edad'].mean()

    # Filter households with "State" as "Oaxaca" and "Age Interviewed" greater than the average
    df_result = df_portad[(df_portad['ent'] == 20.0) & (df_portad['edad'] > avg_age)]

    # Select required columns
    df_result = df_result[['folio', 'edad', 'ent']]

    # Map "State" values to their corresponding names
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
    df_result['ent'] = df_result['ent'].map(state_map)

    return df_result