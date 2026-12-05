import pandas as pd
import numpy as np

def run_query(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]

    # Filter households from Oaxaca
    oaxaca_households = df_portad[df_portad['ent'] == 20]

    # Merge with ah table
    merged_df = pd.merge(oaxaca_households, df_ah, on='folio')

    # Filter households that own a living house
    owning_households = merged_df[merged_df['ah03a'] == 1]

    # Filter households from Distrito Federal that own a living house
    df_portad = tables["ii_portad"]
    df_ah = tables["ii_ah"]
    df_portad_df = df_portad[df_portad['ent'] == 9]
    merged_df_df = pd.merge(df_portad_df, df_ah, on='folio')
    owning_households_df = merged_df_df[merged_df_df['ah03a'] == 1]

    # Calculate average value of living house in Distrito Federal
    avg_value = owning_households_df['ah04a_2'].mean()

    # Filter households from Oaxaca with value greater than average
    result = owning_households[owning_households['ah04a_2'] > avg_value]

    # Select required columns
    result = result[['folio', 'ent', 'ah04a_2']]

    # Rename columns
    result = result.rename(columns={'folio': 'Household ID', 'ent': 'State', 'ah04a_2': 'Value living house'})

    # Map state values to names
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
    result['State'] = result['State'].map(state_map)

    return result